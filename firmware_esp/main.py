import os


def bootstrap():
    # 檢查是否需要進入 Web Config 模式
    try:
        if "web_config.flag" in os.listdir():
            import web_setting
            web_setting.run()
            return
    except Exception as e:
        print("Bootstrap error:", e)
        
    import app
    app.main()

if __name__ == "__main__":
    bootstrap()
