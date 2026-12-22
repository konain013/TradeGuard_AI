
from fastapi import APIRouter,UploadFile,File
from app.controllers.document_controller import upload_documents 

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

@router.post("/upload")
async def upload_documents_routes(
    lc_file: UploadFile = File(...),
    invoice_file: UploadFile = File(...),
    packing_list_file: UploadFile = File(...)
):
    return await upload_documents(
        lc_file,
        invoice_file,
        packing_list_file
        )


