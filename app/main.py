from starlette.responses import RedirectResponse

from app.routers.auth import router as auth_router
from app.routers.products import router as product_router
from app.seed import init_db
from app.templates import templates
from app.routers.etl import router as etl_router
from app.routers.api import router as api_router
from app.routers.avtorization import router as avtorization_router
from app.routers.change_roles import router as change_roles_router
from app.database import BASE_DIR

from fastapi import FastAPI,Request,HTTPException
from fastapi.staticfiles import StaticFiles

app = FastAPI()
init_db()

app.include_router(auth_router)
app.include_router(product_router)
app.include_router(etl_router)
app.include_router(api_router)
app.include_router(avtorization_router)
app.include_router(change_roles_router)

app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")

@app.exception_handler(401)
def not_logged_in(request: Request,exc: HTTPException):
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("session_id")
    return response

@app.exception_handler(403)
def forbidden(request: Request,exc: HTTPException):
    return templates.TemplateResponse(
        request=request,
        name="403.html",
        context={"needed_role": exc.detail.get("needed_role")},
        status_code=403,
    )
