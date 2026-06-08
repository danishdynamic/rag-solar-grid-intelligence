import asyncio
import json
import os
import httpx

TARGET_URL = "http://127.0.0.1:8000/api/v1/ingest"
DATA_FILE = "solar_fleet_data.json"

async def send_ingestion_request(client: httpx.AsyncClient, document: dict):
    """Fires a document payload at the non-blocking ingestion route."""
    try:
        response = await client.post(TARGET_URL, json=document)
        if response.status_code == 202:
            print(f"✅ Queued successfully: {document['file_name']}")
        else:
            print(f"❌ Failed to queue {document['file_name']}: Status {response.status_code} - {response.text}")
    except Exception as e:
        print(f"💥 Network error sending {document['file_name']}: {str(e)}")

async def main():
    # Safeguard check to ensure the file exists before processing
    if not os.path.exists(DATA_FILE):
        print(f"❌ Aborting seeder: Cannot find data source target at '{DATA_FILE}'")
        return

    # Load the external JSON asset data cleanly
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        solar_dataset = json.load(f)

    print(f"🚀 Initializing parallel seeding of {len(solar_dataset)} asset documents...")
    
    timeout = httpx.Timeout(10.0, connect=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        tasks = [send_ingestion_request(client, doc) for doc in solar_dataset]
        await asyncio.gather(*tasks)
        
    print("\n🏁 All items dispatched! Check your Uvicorn logs to monitor vector processing.")

if __name__ == "__main__":
    asyncio.run(main())