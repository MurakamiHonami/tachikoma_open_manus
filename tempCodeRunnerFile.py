import asyncio
from app.sandbox.client import SANDBOX_CLIENT

async def chat_loop():
    print("=== Daytona チャット ===")
    print("終了するには 'exit' と入力してください。\n")

    try:
        await SANDBOX_CLIENT.create()  # ここでDockerコンテナ作成
    except Exception as e:
        print("初期化エラー:", e)
        return

    while True:
        prompt = input("あなた: ").strip()
        if prompt.lower() == "exit":
            print("チャット終了")
            break
        if not prompt:
            print("プロンプトが空です。")
            continue

        try:
            response = await SANDBOX_CLIENT.run_command(prompt)
            print("Daytona:", response)
        except Exception as e:
            print("エラー:", e)

    await SANDBOX_CLIENT.cleanup()  # 終了処理

asyncio.run(chat_loop())
