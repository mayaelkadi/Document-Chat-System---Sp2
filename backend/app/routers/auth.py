"""
Authentication router - handles user login/logout with simple session-based auth
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import Optional

from ..models.database import get_db
from ..models.tables import User, Session as DBSession
from ..models.schemas import LoginRequest, LoginResponse, UserInfo

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Simple login - creates or retrieves user by username (no password required)
    Returns a session ID to be used in subsequent requests
    """
    username = request.username.strip()

    if not username or len(username) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username must be at least 2 characters long"
        )

    # Get or create user
    user = db.query(User).filter(User.username == username).first()
    if not user:
        user = User(username=username)
        db.add(user)
        db.commit()
        db.refresh(user)

    # Create session
    session = DBSession.create_session(user.id)
    db.add(session)
    db.commit()
    db.refresh(session)

    return LoginResponse(
        session_id=session.session_id,
        username=user.username,
        user_id=user.id
    )


@router.post("/logout")
async def logout(
    x_session_id: Optional[str] = Header(None, alias="X-Session-ID"),
    db: Session = Depends(get_db)
):
    """
    Logout - destroys the current session
    """
    if not x_session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No session ID provided"
        )

    session = db.query(DBSession).filter(DBSession.session_id == x_session_id).first()
    if session:
        db.delete(session)
        db.commit()

    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserInfo)
async def get_current_user(
    x_session_id: Optional[str] = Header(None, alias="X-Session-ID"),
    db: Session = Depends(get_db)
):
    """
    Get current user info based on session ID
    """
    if not x_session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No session ID provided"
        )

    session = db.query(DBSession).filter(DBSession.session_id == x_session_id).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session"
        )

    if session.is_expired():
        db.delete(session)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired"
        )

    user = db.query(User).filter(User.id == session.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserInfo(
        id=user.id,
        username=user.username,
        created_at=user.created_at.isoformat()
    )


def get_current_user_from_session(
    x_session_id: Optional[str] = Header(None, alias="X-Session-ID"),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency function to get current user from session
    Used in protected routes
    """
    print(f"[AUTH DEBUG] Received session ID: {x_session_id}")

    if not x_session_id:
        print("[AUTH DEBUG] No session ID provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Session"}
        )

    session = db.query(DBSession).filter(DBSession.session_id == x_session_id).first()

    if not session:
        print(f"[AUTH DEBUG] Session not found in database: {x_session_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session"
        )

    if session.is_expired():
        db.delete(session)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired"
        )

    user = db.query(User).filter(User.id == session.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user
