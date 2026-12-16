import os
from dotenv import load_dotenv,find_dotenv
from langchain_classic import hub
from langchain_groq import ChatGroq
from langchain_classic.tools import Tool
from langchain_classic.agents import AgentExecutor,create_react_agent
from langchain_experimental.utilities import PythonREPL
from langchain_community.utilities import GoogleSerperAPIWrapper

load_dotenv(find_dotenv())


#function to perform smoke test not mandatory(used because written in question)
def test_tool(repl_tool,search_tool):
  print("testing Python REPL")
  result=repl_tool.invoke('print(1250 * 1.08)')
  print(f"Python tool result: {result}")
  print("testing Search Tool")
  result= search_tool.invoke("Who is the founder of Tesla?")
  print(f"Search tool result: {result}")
  

def main():
  groq_api_key=os.environ["GROQ_API_KEY"]
  serper_api_key=os.environ["SERPER_API_KEY"]
  
  #initializing an LLM
  groq_llm=ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=groq_api_key,
    temperature=0
  )
  
  #initializing a python REPL function(REPL function can run python code using an tool)
  python_repl=PythonREPL()
  
  #declaring an repl tool using langChain with name,description,funtion to call 
  repl_tool=Tool(
    name="python_repl",
    description=("Use this tool to execute Python code for accurate mathematical calculations.Provide valid python code as input"),
    func=python_repl.run    
  )
  
  #initializing an serper tool which enables to search web 
  serper_search=GoogleSerperAPIWrapper(serper_api_key=serper_api_key)
  
  #declaring an search tool using langChain name,description,funtion to call
  search_tool=Tool(
    name="serper_search",
    description="Use this tool to search live web for current information, market price, financial news and factual information",
    func=serper_search.run
  )
  
  #performing Smoke test
  print("Smoke Test of functions")
  test_tool(repl_tool,search_tool)
  
  
  #pull react prompt fromm langChain hub
  react_prompt = hub.pull("hwchase17/react",dangerously_pull_public_prompt=True) # makes sure that error dangersouly pull public prompt is not thrown after program 
  
  
  #python only reAct Agent
  print("\n Python only reAct agent")
  python_agent=create_react_agent(  #creating an react agent to run python code entered by user in prompt
    llm=groq_llm,
    tools=[repl_tool],
    prompt=react_prompt
  )
  python_executor=AgentExecutor(  #creating an agent executor that will actually run the agent
    agent=python_agent,
    tools=[repl_tool],
    verbose=True
  )
  calculation_question=("If $ 450 amounts to $ 630 in 6 years, what will it amount to in 2 years at the same interest rate?") #sample user question
  python_result=python_executor.invoke({"input":calculation_question}) #calling the executor and passing it the user question
  
  print("Agent Final Answer:")
  print(python_result["output"]) #printing agent output
  
  
  #search + Python reAct Agent but for requuirement of question we are making both tools availavble
  print("Pyton Search using Serper")
  available_tools=[repl_tool,search_tool]
  search_agent=create_react_agent(#creating an react agent to run seach on web entered by user in prompt
    llm=groq_llm,
    tools=available_tools,
    prompt=react_prompt
  )
  search_executor=AgentExecutor( #creating an agent executor that will actually run the agent
    agent=search_agent,
    tools=available_tools,
    verbose=True
  )
  search_question=("What is the closing stock price of Nifty today?") #sample user question
  search_result=search_executor.invoke({"imput":search_question})  #calling the executor and passing it the user question
  print("Agent Fianl Answer")
  print(search_result["output "])#printing agent output
  
if __name__=="__main__":
  main()
  