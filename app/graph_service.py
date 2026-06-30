from typing import TypedDict

from langgraph.graph import StateGraph,START,END
from app.llm_service import (
    build_requirement_analysis_prompt,
    build_module_design_prompt,
    build_database_design_prompt,
    build_api_design_prompt,
    build_page_design_prompt,
    build_code_generation_prompt,
    build_test_cases_prompt,
    build_readme_prompt,
    call_deepseek_api
)

class SoftwareFactoryState(TypedDict,total=False):
    user_requirement:str
    requirement_analysis:str
    module_design:str
    database_design:str
    api_design:str
    page_design:str
    code_result:str
    test_cases:str
    readme_result:str

def requirement_analysis_node(state: SoftwareFactoryState):
    user_requirement = state.get("user_requirement")
    if not user_requirement:
        raise ValueError("LangGraph state 中缺少 user_requirement")

    prompt = build_requirement_analysis_prompt(user_requirement)
    requirement_analysis = call_deepseek_api(prompt)

    return {
        "user_requirement": user_requirement,
        "requirement_analysis": requirement_analysis,
    }

def module_design_node(state: SoftwareFactoryState):
    prompt=build_module_design_prompt(
        user_requirement=state['user_requirement'],
        requirement_analysis=state['requirement_analysis']
    )
    module_design = call_deepseek_api(prompt)
    return {
        "module_design":module_design
    }
def database_design_node(state: SoftwareFactoryState):
    prompt=build_database_design_prompt(
        user_requirement=state["user_requirement"],
        requirement_analysis=state["requirement_analysis"],
        module_design=state["module_design"]
    )
    database_design = call_deepseek_api(prompt)
    return {
        "database_design":database_design
    }

def api_design_node(state: SoftwareFactoryState):
    prompt=build_api_design_prompt(
        user_requirement=state["user_requirement"],
        requirement_analysis=state["requirement_analysis"],
        module_design=state["module_design"],
        database_design=state["database_design"]
    )
    api_design = call_deepseek_api(prompt)
    return {
        "api_design":api_design
    }

def page_design_node(state: SoftwareFactoryState):
    prompt=build_page_design_prompt(
        user_requirement=state["user_requirement"],
        requirement_analysis=state["requirement_analysis"],
        module_design=state["module_design"],
        api_design=state["api_design"]
    )
    page_design = call_deepseek_api(prompt)
    return {
        "page_design":page_design
    }

def code_generation_node(state: SoftwareFactoryState):
    prompt=build_code_generation_prompt(
        user_requirement=state["user_requirement"],
        requirement_analysis=state["requirement_analysis"],
        module_design=state["module_design"],
        database_design=state["database_design"],
        api_design=state["api_design"],
        page_design=state["page_design"]
    )
    code_result = call_deepseek_api(prompt)
    return {
        "code_result":code_result
    }

def test_cases_node(state: SoftwareFactoryState):
    prompt=build_test_cases_prompt(
        user_requirement=state["user_requirement"],
        requirement_analysis=state["requirement_analysis"],
        module_design=state["module_design"],
        database_design=state["database_design"],
        api_design=state["api_design"],
        page_design=state["page_design"],
        code_result=state["code_result"]
    )
    test_cases = call_deepseek_api(prompt)
    return {
        "test_cases":test_cases
    }

def readme_generation_node(state: SoftwareFactoryState):
    prompt=build_readme_prompt(
        user_requirement=state["user_requirement"],
        requirement_analysis=state["requirement_analysis"],
        module_design=state["module_design"],
        database_design=state["database_design"],
        api_design=state["api_design"],
        page_design=state["page_design"],
        code_result=state["code_result"],
        test_cases=state["test_cases"]
    )
    readme_result = call_deepseek_api(prompt)
    return {
        "readme_result":readme_result
    }

def build_software_factory_graph():
    graph_builder=StateGraph(SoftwareFactoryState)
    graph_builder.add_node("requirement_analysis", requirement_analysis_node)
    graph_builder.add_node("module_design", module_design_node)
    graph_builder.add_node("database_design", database_design_node)
    graph_builder.add_node("api_design", api_design_node)
    graph_builder.add_node("page_design", page_design_node)
    graph_builder.add_node("code_generation", code_generation_node)
    graph_builder.add_node("test_cases", test_cases_node)
    graph_builder.add_node("readme_generation", readme_generation_node)

    graph_builder.add_edge(START, "requirement_analysis")
    graph_builder.add_edge("requirement_analysis", "module_design")
    graph_builder.add_edge("module_design", "database_design")
    graph_builder.add_edge("database_design", "api_design")
    graph_builder.add_edge("api_design", "page_design")
    graph_builder.add_edge("page_design", "code_generation")
    graph_builder.add_edge("code_generation", "test_cases")
    graph_builder.add_edge("test_cases", "readme_generation")
    graph_builder.add_edge("readme_generation", END)
    graph=graph_builder.compile()
    return graph

software_factory_graph=build_software_factory_graph()
def run_software_factory_graph(user_requirement: str) -> SoftwareFactoryState:
    initial_state = {
        "user_requirement": user_requirement
    }

    final_state = software_factory_graph.invoke(initial_state)

    return final_state




