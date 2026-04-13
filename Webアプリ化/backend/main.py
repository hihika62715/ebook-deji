"""
電子書籍+漫画 自動生成 Web API
Pattern 2: ユーザー自身のAPIキーを使用
"""
import asyncio
import json
import uuid
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from phases.research import run_research
from phases.manuscript import generate_manuscript, generate_image_prompts
from phases.manga import generate_story, generate_scenario, generate_csv
from phases.image_gen import generate_all_illustrations, generate_all_manga_pages
from phases.docx_builder import build_final_docx

app = FastAPI(title="電子書籍+漫画 自動生成API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# jobs/{job_id}/ に出力を保存
JOBS_DIR = Path(__file__).parent.parent / "jobs"
JOBS_DIR.mkdir(exist_ok=True)

# ジョブ進捗をメモリ管理
jobs: dict[str, dict] = {}


# ── リクエストモデル ──────────────────────────────────────

class GenerateRequest(BaseModel):
    theme: str
    subtitle: str = ""
    target_reader: str = ""
    color_mode: str = "full"  # "full" or "mono"
    manga_pages_per_chapter: int = 4
    anthropic_api_key: str
    gemini_api_key: str
    tavily_api_key: str = ""


# ── ジョブ状態更新ヘルパー ────────────────────────────────

def update_job(job_id: str, phase: str, progress: int, message: str = "", error: str = ""):
    jobs[job_id] = {
        "status": "error" if error else ("done" if progress >= 100 else "running"),
        "phase": phase,
        "progress": progress,
        "message": message,
        "error": error,
    }
    print(f"[{job_id[:8]}] {phase} ({progress}%) {message}")


# ── パイプライン本体 ──────────────────────────────────────

async def run_pipeline(job_id: str, req: GenerateRequest):
    out_dir = JOBS_DIR / job_id
    out_dir.mkdir(exist_ok=True)

    keys = {
        "anthropic": req.anthropic_api_key,
        "gemini": req.gemini_api_key,
        "tavily": req.tavily_api_key,
    }

    try:
        # Phase 2: リサーチ
        update_job(job_id, "リサーチ中", 5, "5層リサーチを実行しています...")
        research = await asyncio.to_thread(
            run_research, req.theme, keys["tavily"], out_dir
        )

        # Phase 3-4: 原稿執筆
        update_job(job_id, "原稿執筆中", 20, "25,000字の原稿を生成しています...")
        manuscript_raw = await asyncio.to_thread(
            generate_manuscript, req.theme, req.subtitle, req.target_reader,
            research, keys["anthropic"], out_dir
        )

        # Phase 5: 挿絵プロンプト生成
        update_job(job_id, "挿絵プロンプト生成中", 35, "画像プロンプトを設計しています...")
        image_prompts = await asyncio.to_thread(
            generate_image_prompts, manuscript_raw, keys["anthropic"], out_dir
        )

        # Phase 5b: 挿絵生成（Gemini API）
        update_job(job_id, "挿絵生成中", 40, f"挿絵を生成しています（最大23枚）...")
        await asyncio.to_thread(
            generate_all_illustrations, image_prompts, keys["gemini"], out_dir,
            lambda i, total: update_job(job_id, "挿絵生成中", 40 + int(i / total * 20),
                                        f"挿絵 {i}/{total}枚 生成中...")
        )

        # Phase 7a-b: 漫画ストーリー・シナリオ
        update_job(job_id, "漫画シナリオ生成中", 60, "漫画のストーリーを設計しています...")
        story = await asyncio.to_thread(
            generate_story, manuscript_raw, req.manga_pages_per_chapter,
            keys["anthropic"], out_dir
        )
        scenario = await asyncio.to_thread(
            generate_scenario, story, keys["anthropic"], out_dir
        )

        # Phase 7d: CSV生成
        update_job(job_id, "コマ割り設計中", 70, "漫画のコマ割りを設計しています...")
        csv_path = await asyncio.to_thread(
            generate_csv, scenario, story, req.color_mode, out_dir
        )

        # Phase 7e: 漫画ページ生成（Gemini API）
        update_job(job_id, "漫画ページ生成中", 75, "漫画ページを生成しています（最大20枚）...")
        await asyncio.to_thread(
            generate_all_manga_pages, csv_path, keys["gemini"], out_dir,
            lambda i, total: update_job(job_id, "漫画ページ生成中", 75 + int(i / total * 15),
                                        f"漫画ページ {i}/{total}枚 生成中...")
        )

        # Phase 8: 最終DOCX
        update_job(job_id, "DOCX生成中", 92, "最終ファイルをまとめています...")
        await asyncio.to_thread(build_final_docx, out_dir)

        update_job(job_id, "完了", 100, "生成が完了しました！")

    except Exception as e:
        update_job(job_id, "エラー", 0, error=str(e))
        raise


# ── エンドポイント ────────────────────────────────────────

@app.post("/api/generate")
async def start_generation(req: GenerateRequest):
    """生成ジョブを開始する"""
    job_id = str(uuid.uuid4())
    jobs[job_id] = {"status": "running", "phase": "開始中", "progress": 0, "message": "", "error": ""}
    asyncio.create_task(run_pipeline(job_id, req))
    return {"job_id": job_id}


@app.get("/api/progress/{job_id}")
async def get_progress_sse(job_id: str):
    """SSEでリアルタイム進捗を配信する"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="ジョブが見つかりません")

    async def event_stream():
        while True:
            job = jobs.get(job_id, {})
            yield f"data: {json.dumps(job, ensure_ascii=False)}\n\n"
            if job.get("status") in ("done", "error"):
                break
            await asyncio.sleep(1)

    return StreamingResponse(event_stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/download/{job_id}")
async def download_result(job_id: str):
    """完成したDOCXをダウンロードする"""
    docx_path = JOBS_DIR / job_id / "final_book.docx"
    if not docx_path.exists():
        raise HTTPException(status_code=404, detail="ファイルが見つかりません（まだ生成中の可能性があります）")
    return FileResponse(
        str(docx_path),
        filename="電子書籍_漫画付き.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@app.get("/api/status/{job_id}")
async def get_status(job_id: str):
    """ジョブの現在状態を返す"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="ジョブが見つかりません")
    return jobs[job_id]


# フロントエンドの静的ファイルを配信
frontend_dir = Path(__file__).parent.parent / "frontend" / "public"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
