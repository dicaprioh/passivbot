import requests
import json
import time

# 諛깊뀒?ㅽ듃 ?쒖옉
print("諛깊뀒?ㅽ듃 ?쒖옉...")
response = requests.post("http://localhost:8003/backtest", json={
    "config_path": "configs/template.json",
    "exchange": "okx",
    "disable_plotting": True
})

if response.status_code == 200:
    result = response.json()
    task_id = result.get("task_id")
    print(f"諛깊뀒?ㅽ듃 ?묒뾽 ?쒖옉?? Task ID: {task_id}")
    
    # ?묒뾽 ?곹깭 紐⑤땲?곕쭅
    while True:
        task_response = requests.get(f"http://localhost:8003/backtest/tasks/{task_id}")
        if task_response.status_code == 200:
            task_info = task_response.json()
            status = task_info.get("status")
            progress = task_info.get("progress", 0)
            
            print(f"?곹깭: {status}, 吏꾪뻾瑜? {progress}%")
            
            if status == "completed":
                print("諛깊뀒?ㅽ듃 ?꾨즺!")
                if task_info.get("result"):
                    print("寃곌낵:")
                    print(json.dumps(task_info["result"], indent=2))
                break
            elif status == "failed":
                print(f"諛깊뀒?ㅽ듃 ?ㅽ뙣: {task_info.get('error')}")
                break
            
            # 理쒓렐 濡쒓렇 異쒕젰
            if task_info.get("output_lines"):
                recent_logs = task_info["output_lines"][-3:]
                for log in recent_logs:
                    print(f"LOG: {log}")
            
            time.sleep(5)
        else:
            print(f"?묒뾽 ?곹깭 議고쉶 ?ㅽ뙣: {task_response.status_code}")
            break
else:
    print(f"諛깊뀒?ㅽ듃 ?쒖옉 ?ㅽ뙣: {response.status_code}")
    print(response.text)

