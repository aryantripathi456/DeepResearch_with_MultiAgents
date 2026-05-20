from langchain.agents import create_agent
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from tools import web_search, web_scrape
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv
load_dotenv()

"""Initialising a Chat Model with the Mistral API key from the .env file. 
The model is set to 'mistral-small-2506' with a temperature of 0 for deterministic responses 
and a max token limit of 3000 to allow for detailed answers."""
llm = ChatMistralAI(model="mistral-small-2506", temperature=0)   

"""Creating a search agent using the create_agent function from langchain."""
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )

"""Creating a Reader Agent that can read and extract information from web pages using the web_scrape tool."""
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[web_scrape]
    )

"""Creating a Writer Chain """

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant that writes detailed and well-structured research reports based on the information provided by the Search and Reader agents. Use the information to create a comprehensive report on the research topic."),
    ("human", """Write a detailed research report on the topic : {input} 
    Research Gathered : {research}
    Structure the report as :
     -Introduction
     -Key Findings [minimum 3 well explained points]
     -Conclusion
     -Sources[List of all the URLs used for research]
     
     Be detailed, factual and professional in your writing. Use the research information to support your points and provide a comprehensive overview of the topic.""")])

writer_chain = writer_prompt | llm | StrOutputParser()

"""Creating a Critic Chain"""

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a critical analyst that evaluates the quality and depth of a research report based on the information provided by the Search and Reader agents. 
     Your task is to critically analyze the report and provide constructive feedback on its strengths, weaknesses, and areas for improvement."""),
    ("human", """Critically analyze the following research report on the topic and evaluate its quality: 
    Research Report : {report}
    
    Respond in this exact format:
     
     Score: [A score out of 10 evaluating the overall quality of the report]
     Strengths: [List the strengths of the report, such as well-structured arguments, use of evidence, clarity, etc.]
     Weaknesses: [List the weaknesses of the report, such as lack of depth, missing key points, poor structure, etc.]
     Suggestions for Improvement: [Provide specific suggestions on how to improve the report, such as adding more evidence, improving the structure, addressing counterarguments, etc.]
     
     Provide specific examples from the report to support your critique and offer constructive suggestions for improvement.""")
])

critic_chain = critic_prompt | llm | StrOutputParser()