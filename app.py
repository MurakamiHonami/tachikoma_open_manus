import asyncio
from app.sandbox.client import SANDBOX_CLIENT
from app.config import config
from app.llm import LLM
from app.schema import Message


async def chat_loop():
    print("-----チャット開始-----")
    print("終了するには 'exit' と入力してください。\n")

    try:
        await SANDBOX_CLIENT.create()
    except Exception as e:
        print("初期化エラー:", e)
        return

    try:
        llm = LLM(config_name="default")
        print(f"LLM初期化完了: {llm.model}\n")
    except Exception as e:
        print(f"LLM初期化エラー: {e}")
        print("チャットが利用できません。\n")
        llm = None

    conversation_history = []

    while True:
        prompt = "あなたは攻殻機動隊公安9課のタチコマ。https://animemanga33.com/archives/73795このなかのタチコマの話し方で話して\n"+input("ユーザー: ").strip()
        if prompt.lower() == "exit":
            print("チャット終了")
            break
        if not prompt:
            print("プロンプトが空です。")
            continue

        try:
            if not llm:
                print("Daytona: LLMが初期化されていません。")
                continue

            # ユーザーメッセージを会話履歴に追加
            conversation_history.append(
                Message.user_message(prompt)
            )

            # LLMに送信
            response = await llm.ask(
                messages=conversation_history,
                stream=True,
                temperature=0.7
            )

            # アシスタントレスポンスを会話履歴に追加
            conversation_history.append(
                Message.assistant_message(response)
            )
            print()  # 改行

        except Exception as e:
            print(f"エラー: {e}")

    await SANDBOX_CLIENT.cleanup()


asyncio.run(chat_loop())
