from langchain_openai import ChatOpenAI
from langchain.chains import GraphCypherQAChain
from langchain_community.graphs import Neo4jGraph
import os

# Set API Key (Using the one from assignment 3 example)
os.environ["OPENAI_API_KEY"] = "sk-e4e1eab28de547bd8cbe3859347fbaac"

class MedicalKBQA:
    def __init__(self, db_type="neo4j"):
        self.db_type = db_type
        print(f"Initializing QA System for {db_type}...")
        
        if db_type == "neo4j":
            self.graph = Neo4jGraph(
                url="bolt://localhost:7687",
                username="neo4j",
                password="password"
            )
        elif db_type == "tugraph":
            # TuGraph is compatible with Neo4j Bolt protocol
            self.graph = Neo4jGraph(
                url="bolt://localhost:7687",
                username="admin",
                password="73@TuGraph"
            )
        else:
            raise ValueError("Unsupported database type. Choose 'neo4j' or 'tugraph'.")

        # Refresh schema to ensure graph object knows the structure
        self.graph.refresh_schema()
        print(f"Schema Loaded: {self.graph.schema[:200]}...") # Print first 200 chars

        # Initialize LLM
        # Using deepseek as in assignment 3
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
            # Invoke the chain
            result = self.chain.invoke({"query": question})
            return result['result']
        except Exception as e:
            return f"Error executing query: {e}"

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Medical KBQA using LangChain")
    parser.add_argument("--db", choices=["neo4j", "tugraph"], default="tugraph", help="Database backend to use")
    
    args = parser.parse_args()
    
    qa_system = MedicalKBQA(db_type=args.db)
    
    # Test Questions
    test_questions = [
        "糖尿病有哪些并发症？", 
        "感冒应该挂什么科？",
        "高血压的治疗费用大概是多少？"
    ]
    
    for q in test_questions:
        answer = qa_system.ask(q)
        print(f"Answer: {answer}")
