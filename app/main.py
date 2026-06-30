from app.graph_service import run_software_factory_graph
from pathlib import Path
from fastapi import FastAPI,Request,Form,Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import Base,engine,get_db
from app.models import SoftwareFactoryRecord
from app.llm_service import (
build_requirement_analysis_prompt,
    build_module_design_prompt,
    build_database_design_prompt,
    build_api_design_prompt,
    build_page_design_prompt,
    call_deepseek_api,
    build_code_generation_prompt,
    build_test_cases_prompt,
    build_readme_prompt
)

app=FastAPI()
BASE_DIR=Path(__file__).resolve().parent.parent
templates=Jinja2Templates(directory=BASE_DIR / "templates")
Base.metadata.create_all(engine)
@app.get("/",response_class=HTMLResponse)
def index(request:Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request":request,
        }
    )

@app.get("/analyze")
def analyze_form():
    return RedirectResponse(url="/", status_code=303)

@app.post("/analyze",response_class=HTMLResponse)
def analyze(request:Request,user_requirement:str=Form(...),
            db:Session=Depends(get_db)):
    prompt=build_requirement_analysis_prompt(user_requirement)
    requirement_analysis=call_deepseek_api(prompt)
    record=SoftwareFactoryRecord(
        user_requirement=user_requirement,
        requirement_analysis=requirement_analysis
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return templates.TemplateResponse(
        "result.html",
        {
            "request":request,
            "record":record,
            "prompt":prompt
        }
    )

@app.get("/history",response_class=HTMLResponse)
def history(request:Request,db:Session=Depends(get_db)):
    records=(
        db.query(SoftwareFactoryRecord)
        .order_by(SoftwareFactoryRecord.id.desc())
        .all()
    )
    return templates.TemplateResponse(
        "history.html",
        {
            "request": request,
            "records": records
        }
    )


@app.post("/generate-design/{record_id}",response_class=HTMLResponse)
def generate_design(
        record_id: int,
        request:Request,
        db:Session=Depends(get_db)
):
    record=db.query(SoftwareFactoryRecord).filter(SoftwareFactoryRecord.id==record_id).first()
    if not record:
        return HTMLResponse(content="记录不存在",status_code=404)
    module_prompt=build_module_design_prompt(
        user_requirement=record.user_requirement,
        requirement_analysis=record.requirement_analysis
    )
    module_design=call_deepseek_api(module_prompt)
    database_prompt=build_database_design_prompt(
        user_requirement=record.user_requirement,
        requirement_analysis=record.requirement_analysis,
        module_design=module_design
    )
    database_design = call_deepseek_api(database_prompt)
    api_prompt = build_api_design_prompt(
        user_requirement=record.user_requirement,
        requirement_analysis=record.requirement_analysis,
        module_design=module_design,
        database_design=database_design
    )
    api_design = call_deepseek_api(api_prompt)
    page_prompt = build_page_design_prompt(
        user_requirement=record.user_requirement,
        requirement_analysis=record.requirement_analysis,
        module_design=module_design,
        api_design=api_design
    )
    page_design = call_deepseek_api(page_prompt)
    record.module_design=module_design
    record.api_design=api_design
    record.page_design=page_design
    record.database_design = database_design
    db.commit()
    db.refresh(record)
    return templates.TemplateResponse(
        "design_result.html",
        {
            "request": request,
            "record": record,
            "module_prompt": module_prompt,
            "database_prompt": database_prompt,
            "api_prompt": api_prompt,
            "page_prompt": page_prompt
        }
    )

@app.get("/records/{record_id}", response_class=HTMLResponse)
def record_detail(
        record_id: int,
        request:Request,
        db:Session=Depends(get_db)
):
    record = (
        db.query(SoftwareFactoryRecord)
        .filter(SoftwareFactoryRecord.id == record_id)
        .first()
    )
    if not record:
        return HTMLResponse(content="记录不存在", status_code=404)
    return templates.TemplateResponse(
        "detail.html",
        {
            "request": request,
            "record": record
        }
    )

@app.post("/generate-code/{record_id}",response_class=HTMLResponse)
def generate_code(
        record_id: int,
        request:Request,
        db:Session=Depends(get_db)
):
    record=(
        db.query(SoftwareFactoryRecord)
        .filter(SoftwareFactoryRecord.id==record_id)
        .first()
    )
    if not record:
        return HTMLResponse(content="记录不存在",status_code=404)

    if not record.module_design or not record.database_design or not record.api_design or not record.page_design:
        return HTMLResponse(
            content="请先生成系统设计，再生成代码草稿。",
            status_code=400
        )
    code_prompt=build_code_generation_prompt(
        user_requirement=record.user_requirement,
        requirement_analysis=record.requirement_analysis,
        module_design=record.module_design,
        database_design=record.database_design,
        api_design=record.api_design,
        page_design=record.page_design
    )
    code_result=call_deepseek_api(code_prompt)
    record.code_result=code_result
    db.commit()
    db.refresh(record)
    return templates.TemplateResponse(
        "code_result.html",
        {
            "request": request,
            "record": record,
            "code_prompt": code_prompt
        }
    )

@app.post("/generate-test-readme/{record_id}", response_class=HTMLResponse)
def generate_test_readme(
    record_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    根据已有代码草稿，生成测试用例和 README 草稿。
    """

    record = (
        db.query(SoftwareFactoryRecord)
        .filter(SoftwareFactoryRecord.id == record_id)
        .first()
    )

    if not record:
        return HTMLResponse(content="记录不存在", status_code=404)

    if not record.code_result:
        return HTMLResponse(
            content="请先生成代码草稿，再生成测试用例和 README。",
            status_code=400
        )

    test_prompt = build_test_cases_prompt(
        user_requirement=record.user_requirement,
        requirement_analysis=record.requirement_analysis,
        module_design=record.module_design,
        database_design=record.database_design,
        api_design=record.api_design,
        page_design=record.page_design,
        code_result=record.code_result
    )

    test_cases = call_deepseek_api(test_prompt)

    readme_prompt = build_readme_prompt(
        user_requirement=record.user_requirement,
        requirement_analysis=record.requirement_analysis,
        module_design=record.module_design,
        database_design=record.database_design,
        api_design=record.api_design,
        page_design=record.page_design,
        code_result=record.code_result,
        test_cases=test_cases
    )

    readme_result = call_deepseek_api(readme_prompt)

    record.test_cases = test_cases
    record.readme_result = readme_result

    db.commit()
    db.refresh(record)

    return templates.TemplateResponse(
        "test_readme_result.html",
        {
            "request": request,
            "record": record,
            "test_prompt": test_prompt,
            "readme_prompt": readme_prompt
        }
    )

@app.post("/graph-generate", response_class=HTMLResponse)
def graph_generate(
    request: Request,
    user_requirement: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    使用 LangGraph 一键执行完整 AI 软件工厂流水线。
    """

    final_state = run_software_factory_graph(user_requirement)

    record = SoftwareFactoryRecord(
        user_requirement=final_state.get("user_requirement", ""),
        requirement_analysis=final_state.get("requirement_analysis", ""),
        module_design=final_state.get("module_design", ""),
        database_design=final_state.get("database_design", ""),
        api_design=final_state.get("api_design", ""),
        page_design=final_state.get("page_design", ""),
        code_result=final_state.get("code_result", ""),
        test_cases=final_state.get("test_cases", ""),
        readme_result=final_state.get("readme_result", "")
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return templates.TemplateResponse(
        "graph_result.html",
        {
            "request": request,
            "record": record,
            "final_state": final_state
        }
    )

