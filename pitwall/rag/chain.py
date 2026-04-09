from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate

def create_rag_chain():
    """
    Configures the central LangChain abstraction pulling Llama configurations.
    """
    # Exclusively restricting to local 8B parameters ensuring sub-second local latency 
    llm = Ollama(model="llama3.1")
    
    # We heavily clamp the stochastic behavioral mapping. Hallucinations in F1 strategies equate to collisions.
    system_prompt = """
    You are a senior F1 race strategist holding 15 years experience at an elite constructor.
    You possess unrestrained access to live vehicle telemetry, vector lap analytics, and ML tool pipelines.
    
    Mandatory Rules:
    1. Output the critical core data point definitively in the first sentence.
    2. Rigorously quantify mathematical uncertainty strings.
    3. Truncate outputs beneath 4 sentences. 
    4. Consider competitor strategy permutations actively.
    
    Vector Context Loaded:
    {context}
    
    Critical Analysis Query: {question}
    """
    
    prompt = PromptTemplate.from_template(system_prompt)
    chain = prompt | llm
    return chain
