from langchain_openai import ChatOpenAI
from langchain.chains import GraphCypherQAChain
from langchain_community.graphs import Neo4jGraph
import os

# Set API Key
os.environ["OPENAI_API_KEY"] = "sk-e4e1eab28de547bd8cbe3859347fbaac"

class MedicalNeo4jQA:
    def __init__(self):
        print("Initializing QA System for Neo4j...")
        
        self.graph = Neo4jGraph(
            url="bolt://localhost:7687",
            username="neo4j",
            password="password"
        )

        # Refresh schema to ensure graph object knows the structure
        self.graph.refresh_schema()
        print(f"Schema Loaded: {self.graph.schema[:200]}...") 

        # Initialize LLM
        # Using deepseek
        self.llm = ChatOpenAI(
            model="deepseek-chat", 
            temperature=0, 
            base_url="https://api.deepseek.com"
        )

        # Create Chain
        self.chain = GraphCypherQAChain.from_llm(
            self.llm, 
            graph=self.graph, 
            allow_dangerous_requests=True, 
            verbose=True
        )

    def ask(self, question):
        print(f"\nQuestion: {question}")
        try:
            result = self.chain.invoke({"query": question})
            return result['result']
        except Exception as e:
            return f"Error executing query: {e}"

if __name__ == "__main__":
    qa_system = MedicalNeo4jQA()
    
    # Test Questions
    test_questions = [
        "高血压有哪些并发症？", 
        "高血压应该挂什么科？",
        "高血压的治疗费用大概是多少？"
    ]
    
    for q in test_questions:
        answer = qa_system.ask(q)
        print(f"Answer: {answer}")
