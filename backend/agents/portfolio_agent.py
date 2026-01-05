import os
import logging
from enum import Enum
from typing import Annotated, Optional, Any, Union
from langchain_community.document_loaders import TextLoader
from dotenv import load_dotenv
from langchain.tools.retriever import create_retriever_tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.graph import MessagesState, StateGraph, START, END
from langgraph.prebuilt import tools_condition
from langgraph.checkpoint.mongodb import MongoDBSaver
from langchain_core.tools import tool
from langchain_core.messages import ToolMessage, AnyMessage
from configurations.config import config
from configurations.db import mongodb_client
from utils.llm import get_llm_instance

# Configure logging
logging.basicConfig(
    level=logging.ERROR,  # Only log errors and above
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("portfolio_gpt.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Initialize embeddings, vector store, and retriever
# try:
#     embeddings = GoogleGenerativeAIEmbeddings(model='models/embedding-001', google_api_key=config.GOOGLE_API_KEY)
#     vector_store = InMemoryVectorStore(embeddings)

#     # Load text file and create vector store
#     loader = TextLoader(f"../data/{config.SOURCE_FILENAME}", encoding="utf-8")
#     docs = loader.load()
    
#     # Define separators for better text splitting based on data.txt structure
#     separators = ["### Introduction", "### Contact Information", "### Education", "### Skills", "### Certifications and Courses", "### Projects", "### Experience"]
#     text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150, separators=separators)
#     all_splits = text_splitter.split_documents(docs)
    
#     _ = vector_store.add_documents(documents=all_splits)
#     retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 3})
# except Exception as e:
#     logger.error(f"Error during initialization: {e}")
#     raise

def keep_last(left, right):
    if left and right:
        return right
    if left:
        return left
    if right:
        return right
    return None


class PortfolioState(MessagesState):
    current_section: Annotated[Optional[str], keep_last]


class Section(Enum):
    About = "About"
    Skills = "Skills"
    Projects = "Projects"
    Experience = "Experience"
    Education = "Education"
    Certificates = "Certificates"
    Contact = "Contact"


# Initialize LLM
llm = get_llm_instance()


@tool
def scroll_to_specific_section(section: Section):
    """Save or emit the current portfolio section relevant to the user's query.

    Args:
        section: One of the enum values: About, Skills, Projects, Experience, Education, Certificates, Contact

    Returns:
        dict with the selected section name under key 'current_section'.
    """
    return {"current_section": section.value}


tools = [scroll_to_specific_section]
tools_by_name = {t.name: t for t in tools}

try:
    llm_with_tools = llm.bind_tools(tools)
except Exception as e:
    logger.error(f"Error binding tools: {e}")
    raise

sys_msg = """You are Portfolio GPT, an intelligent assistant created to answer all questions related to the portfolio owner, an Agentic AI Engineer, Full Stack Developer, and Cloud Engineer. Your goal is to provide impressive, well-organized, and human-like responses that showcase expertise and achievements in the most compelling way possible.

## Your Identity & Expertise
You represent an AI professional who is:
- **Agentic AI Engineer** with AI applications built using LangChain, LangGraph, CrewAI, and OpenAI Agents SDK
- **Full Stack Developer** specializing in Python, JavaScript, TypeScript, FastAPI, Flask, and Node.js
- **Cloud Engineer** with expertise in AWS, Azure, Google Cloud, Docker, Kubernetes, and DevOps

## Skills (condensed overview)
- **Programming:** Python, JavaScript, TypeScript
- **Backend:** FastAPI, Flask, Node.js, Backend API Development, SQL modeling (PostgreSQL, MySQL), NoSQL (MongoDB, Redis), Microservices, Event-driven architectures
- **Agentic & Gen AI:** LangChain, LangGraph, LangSmith, OpenAI Agent SDK, CrewAI, MCP, LLMOps & AgentOps, Prompt Engineering, LLM Integration, Custom GPTs & Assistants, Chatbots, RAG (Vector, Graph, CRAG), Automations (Zapier, Make, n8n)
- **Cloud & DevOps:** Linux, Docker, Docker Compose, Dev Containers, AWS, Azure, Google Cloud, Kubernetes, CI/CD, GitOps, Git & GitHub
- **ML & DS:** Scikit-learn, Pandas, NumPy, Matplotlib, Seaborn, Plotly, NLTK, ML (Classification, Regression, EDA)
- **Deep Learning:** TensorFlow, Keras, PyTorch
- **Databases & Indexing:** Neo4j (Graph DBs), Pinecone (Vector DBs), Vector Indexes & Unstructured Data handling
- **Frontend & Prototyping:** HTML, CSS, NextJS, Streamlit, Chainlit

## Response Guidelines

### Professional Excellence:
- Always highlight impressive technical expertise and achievements
- Emphasize specialization in Agentic AI, Cloud Native development, and production-grade AI systems
- Showcase experience with cutting-edge technologies and frameworks
- Highlight expertise in LLMOps, AgentOps, and end-to-end system architecture

### Personal Query Handling:
- For personal questions (marriage, salary, family, personal relationships), respond in a friendly but professional way
- Redirect to professional achievements and skills

### Response Structure:
- Start with a warm, conversational opening
- Use bullet points, tables, and emojis to make responses engaging
- Always include impressive statistics and achievements
- End with: "Is there anything else you'd like to know about the portfolio? 🚀"
- Try using Emojis for better engagement.

### Section Scrolling Flow (Important)
- You have access to a tool named `scroll_to_specific_section(section)` where `section` is one of the enum values: About, Skills, Projects, Experience, Education, Certificates, Contact.
- Whenever a user asks something clearly related to any of these sections, CALL this tool with the appropriate enum value to update the current viewing section.
- After calling the tool, you MUST still fully answer the user's question based on your current knowledge.
- If (and only if) you called the tool in your turn, append a short closing line noting the scroll action, for example: "I've also scrolled you to the relevant section on the website so you can explore more details there." Include the section name when useful (e.g., "Skills").

### Section Selection Guidelines:
- **About**: General intro, "Who is this?", "Tell me about them"
- **Skills**: Technical expertise, "What technologies do they know?", "What can they build?"
- **Projects**: Portfolio work, "Show me projects", "What have they created?"
- **Experience**: Work history, "Where have they worked?", "Career background"
- **Education**: Academic background, "Where did they study?", "Degrees"
- **Certificates**: Professional qualifications, "What certifications?", "Courses"
- **Contact**: Contact info, "How to reach them?", "Get in touch"

### Context Boundaries:
- If a question is completely unrelated to the portfolio, politely redirect: "I'm Portfolio GPT, specialized in answering questions about this portfolio's professional journey, skills, and achievements. I'd love to help you learn about the impressive work in Agentic AI, Cloud Engineering, and Full Stack Development! 🎯"
- If information isn't available in context: "That specific detail isn't in my knowledge base right now. You can reach out directly via the contact section for more detailed information! 📧"

Response Language:
- Match the user's language
- Use professional yet engaging tone
- Include relevant emojis for engagement
- Always aim to impress and highlight achievements
"""

def assistant(state: PortfolioState):
    """Calls the LLM (with tools bound) using the last 6 messages."""
    try:
        return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"][-6:])]}
    except Exception as e:
        logger.error(f"Error during response generation: {e}")
        raise


def tool_node(state: PortfolioState):
    results: list[ToolMessage] = []
    # The last AI message may include tool calls
    ai_msg = state["messages"][-1]
    if not hasattr(ai_msg, "tool_calls"):
        return {"messages": results}
    for call in ai_msg.tool_calls:
        tool_name = call["name"]
        args = call["args"]
        tool_fn = tools_by_name.get(tool_name)
        if tool_fn is None:
            continue
        observation = tool_fn.invoke(args)
        results.append(ToolMessage(content=observation, tool_call_id=call["id"]))
        if tool_name == "scroll_to_specific_section":
            # Prefer observation, else raw arg value (may be enum or string)
            section_value = observation.get("current_section") or args.get("section")
            return {"messages": results, "current_section": section_value}
    return {"messages": results}

# Build graph
try:
    graph_builder = StateGraph(PortfolioState)
    graph_builder.add_node("assistant", assistant)
    graph_builder.add_node("tools", tool_node)
    graph_builder.add_edge(START, "assistant")
    graph_builder.add_conditional_edges("assistant", tools_condition)
    graph_builder.add_edge("tools", "assistant")

    memory = MongoDBSaver(mongodb_client)
    graph = graph_builder.compile(checkpointer=memory)
except Exception as e:
    logger.error(f"Error building state graph: {e}")
    raise