from fastapi import HTTPException
from fastapi.params import Depends
from app.auth import get_current_user
from app.models.users import Users


ROLE_LEVELS = {
    "user": 1,
    "trader": 2,
    "admin": 3,
}


# авторизован ли пользователь(вошёл ли)?
def require_user(user: Users | None = Depends(get_current_user)):
    if user is None:

        raise HTTPException(status_code=401, detail="Unauthorized")

    return user


def require_role(min_role):
    def checker(user: Users = Depends(require_user)):
        if ROLE_LEVELS[user.role] < ROLE_LEVELS[min_role]:

            raise HTTPException(
                status_code=403,
                detail=f"Требуется роль {min_role} или выше",
            )

        return user

    return checker