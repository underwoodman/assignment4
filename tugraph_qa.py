from langchain_openai import ChatOpenAI
from langchain.chains import GraphCypherQAChain
from langchain_community.graphs import Neo4jGraph
import os

# Set API Key
os.environ["OPENAI_API_KEY"] = "sk-e4e1eab28de547bd8cbe3859347fbaac"

from typing import List, Dict, Any

class TuGraph(Neo4jGraph):
    """Custom wrapper for TuGraph since it doesn't support explicit Bolt transactions."""
    def query(self, query: str, params: dict = {}) -> List[Dict[str, Any]]:
        # Bypass transaction management (driver.execute_query) used in Neo4jGraph.query
        # TuGraph only supports auto-commit (session.run) via Bolt currently.
        
        # Cleanup potential LLM formatting
        query = query.replace("```cypher", "").replace("```", "").strip()
        if query.lower().startswith("cypher"):
            query = query[6:].strip()
            
        with self._driver.session(database=self._database) as session:
            result = session.run(query, params)
            return [r.data() for r in result]

    def refresh_schema(self) -> None:
        # Define schema manually to avoid incompatible introspection queries on TuGraph
        self.schema = """
Node properties are the following:
ill {name: STRING}
symptom {name: STRING}
department {name: STRING}
class1 {name: STRING}
class2 {name: STRING}
easy_ill_people {name: STRING}
cure_method {name: STRING}
cure_cost {name: STRING}
if_infect {name: STRING}
ill_proportion {name: STRING}
cure_rate {name: STRING}
healing_cycle {name: STRING}

The relationships are the following:
(:ill)-[:has_symptom]->(:symptom)
(:ill)-[:should_see]->(:department)
(:ill)-[:belongs_to_class1]->(:class1)
(:ill)-[:belongs_to_class2]->(:class2)
(:ill)-[:affects_people]->(:easy_ill_people)
(:ill)-[:treated_by]->(:cure_method)
(:ill)-[:costs]->(:cure_cost)
(:ill)-[:is_infectious]->(:if_infect)
(:ill)-[:has_proportion]->(:ill_proportion)
(:ill)-[:has_cure_rate]->(:cure_rate)
(:ill)-[:has_healing_cycle]->(:healing_cycle)
"""

from langchain_core.prompts import PromptTemplate

CYPHER_GENERATION_TEMPLATE = """Task: Generate Cypher statement to query a graph database.
Instructions:
1. Use only the provided relationship types and properties in the schema.
2. Do not use any other relationship types or properties that are not provided.
3. The user asks in Chinese, but the graph schema typically uses English labels (e.g., 'ill', 'symptom'). 
4. You must map the Chinese terms to the correct English labels and relationship types defined in the schema.
   - "Department" / "挂什么科" -> `(n:ill)-[:should_see]->(d:department)`
   - "Cost" / "治疗费用" -> `(n:ill)-[:costs]->(c:cure_cost)`
   - "Complications" / "并发症" -> This information is NOT in the schema. Return: `RETURN 'Data not available' AS answer`
5. Example: "Diabetes" -> (n:ill {{name: '糖尿病'}}).
6. Do not include any preamble or explanation.

Schema:
{schema}

The question is:
{question}
"""

CYPHER_GENERATION_PROMPT = PromptTemplate(
    input_variables=["schema", "question"], 
    template=CYPHER_GENERATION_TEMPLATE
)

class MedicalTuGraphQA:
    def __init__(self):
        print("Initializing QA System for TuGraph...")
        
        # TuGraph is compatible with Neo4j Bolt protocol
        self.graph = TuGraph(
            url="bolt://localhost:7687",
            username="admin",
            password="73@TuGraph",
            database="default"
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
            cypher_prompt=CYPHER_GENERATION_PROMPT,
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
    qa_system = MedicalTuGraphQA()
    
    # Test Questions
    test_questions = [
        "高血压有哪些并发症？", 
        "高血压应该挂什么科？",
        "高血压的治疗费用大概是多少？"
    ]
    
    for q in test_questions:
        answer = qa_system.ask(q)
        print(f"Answer: {answer}")
