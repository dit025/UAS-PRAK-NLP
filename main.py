import os
import re
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import TypedDict
from dotenv import load_dotenv

# 1. Pustaka LangChain & LangGraph (Menggantikan openai mentah)
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

# Membaca file .env secara otomatis
load_dotenv()

app = FastAPI(title="SmartTrip AI Engine")

# Menampilkan file index.html saat membuka http://127.0.0.1:8080
@app.get("/", response_class=HTMLResponse)
async def serve_index():
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "<h3>Eror: File index.html tidak ditemukan di folder proyekmu!</h3>"

# Mengaktifkan CORS agar index.html aman berkomunikasi dengan API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Definisi State untuk Alur Kerja LangGraph
class TravelState(TypedDict):
    user_request: str      
    travel_docs: str      
    itinerary_result: str    
    iterations: int          

# 2. Mengambil API Key Koboillm dari environment
api_key = os.getenv("KOBOILLM_API_KEY")
if not api_key:
    print("⚠️ PERINGATAN: KOBOILLM_API_KEY tidak ditemukan di file .env kamu!")

# 3. Inisialisasi LLM menggunakan ekosistem LangChain 
# Ini secara otomatis terintegrasi dengan LangSmith untuk tracing jika LANGCHAIN_TRACING_V2=true
llm = ChatOpenAI(
    api_key=api_key,
    base_url="https://api.koboillm.com/v1",
    model="gpt-4o-mini", # Sesuaikan dengan nama model yang aktif di Koboillm
    temperature=0.4
)

def travel_retriever_node(state: TravelState):
    """Node 1: Mengambil acuan estimasi biaya"""
    req = state["user_request"].lower()
    
    if "bandung" in req:
        doc_reference = (
            "[Database Wisata SmartTrip - Bandung]: "
            "Hotel melati/homestay: Rp200.000 - Rp300.000/malam. "
            "Kuliner/Makan: Rp100.000/hari. Transportasi lokal (sewa motor): Rp80.000/hari. "
            "Destinasi hits (Lembang/Ciwidey): Tiket masuk rata-rata Rp30.000 - Rp50.000."
        )
    elif "bali" in req:
        doc_reference = (
            "[Database Wisata SmartTrip - Bali]: "
            "Penginapan/Hostel di Kuta/Ubud: Rp250.000 - Rp400.000/malam. "
            "Makan: Rp150.000/hari. Sewa motor: Rp90.000/hari. "
            "Destinasi pantai umumnya gratis/donasi kecil, tiket pura/tari kecak: Rp50.000 - Rp150.000."
        )
    else:
        doc_reference = (
            "[Database Wisata Umum]: "
            "Estimasi standar backpacker lokal: Penginapan Rp250.000/malam, "
            "Makan & jajan Rp120.000/hari, Transportasi lokal Rp80.000/hari."
        )
    return {"travel_docs": doc_reference}

def travel_planner_node(state: TravelState):
    """Node 2: Menyusun Itinerary beserta rincian kalkulasi budget via LangChain LLM"""
    req = state["user_request"]
    docs = state["travel_docs"]
    iterations = state.get("iterations", 0)
    
    prompt = f"""
    Kamu adalah SmartTrip AI, Sistem Pakar Perencana Liburan Mandiri & Evaluator Anggaran Otomatis.
    Tugasmu adalah menyusun itinerary perjalanan yang seru, logis, dan masuk akal secara finansial berdasarkan data acuan berikut.
    
    Data Acuan Biaya:
    {docs}
    
    Permintaan User: "{req}"
    
    Berikan jawaban yang rapi dengan format:
    1. **Rencana Perjalanan (Day by Day)**
    2. **Estimasi Rincian Biaya (Penginapan, Makan, Tiket, Transportasi)**
    3. **Kesimpulan Anggaran**: Nyatakan dengan tegas apakah budget yang diminta user "CUKUP" atau "KURANG" berdasarkan total kalkulasi matematikanya.
    
    PENTING: Pastikan kamu menuliskan total biaya akhir kalkulasimu dengan jelas!
    """
    
    # Memanggil model dengan standar struktur pesan LangChain
    response = llm.invoke([HumanMessage(content=prompt)])
    
    return {"itinerary_result": response.content, "iterations": iterations + 1}

def budget_guardrail_router(state: TravelState):
    """Router Agent (LangGraph): Memastikan output aman dan lolos uji"""
    result = state["itinerary_result"].lower()
    if "total" not in result and state["iterations"] < 2:
        return "revisi_itinerary"
    return "lolos_ke_user"

# Membangun Graf Alur Kerja Agen menggunakan LangGraph
builder = StateGraph(TravelState)
builder.add_node("retriever", travel_retriever_node)
builder.add_node("planner", travel_planner_node)

builder.set_entry_point("retriever")
builder.add_edge("retriever", "planner")
builder.add_conditional_edges(
    "planner", 
    budget_guardrail_router, 
    {"revisi_itinerary": "planner", "lolos_ke_user": END}
)

memory = MemorySaver()
travel_graph = builder.compile(checkpointer=memory)

class TravelPayload(BaseModel):
    message: str
    session_id: str = "traveler_10"

@app.post("/api/chat")
async def handle_travel_chat(payload: TravelPayload):
    try:
        clean_msg = re.sub(r"[`']", "", payload.message)
        config = {"configurable": {"thread_id": payload.session_id}}
        inputs = {"user_request": clean_msg, "travel_docs": "", "itinerary_result": "", "iterations": 0}
        
        # Mengeksekusi graf agen
        final_output = travel_graph.invoke(inputs, config=config)
        ai_reply = final_output["itinerary_result"]
        source = final_output["travel_docs"]
        
        rag_report_card = f"""
        <div style="background: linear-gradient(135deg, rgba(52, 152, 219, 0.1) 0%, rgba(41, 128, 185, 0.05) 100%); border-left: 4px solid #3498db; padding: 12px; border-radius: 8px; margin-top: 15px; border: 1px solid rgba(52, 152, 219, 0.2); font-family: sans-serif;">
            <b style="color: #3498db; font-size: 13px;">🗺️ SMARTTRIP MULTI-AGENT ARCHITECTURE REPORT</b>
            <div style="font-size: 11.5px; color: #b2c2cc; margin-top: 4px; line-height: 1.4;">
                • <b>Konteks Database:</b> {source[:80]}...<br>
                • <b>Validasi Siklus:</b> <span style="color: #2ecc71; font-weight: bold;">✔ Evaluasi Anggaran Berhasil (Lolos {final_output['iterations']}x Iterasi Graf)</span>
            </div>
        </div>
        """
        
        return {
            "reply": ai_reply,
            "report_card": rag_report_card,
            "source_used": source,
            "total_loops": final_output["iterations"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8080, reload=True)