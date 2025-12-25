import requests

url = "https://api.minimax.io/v1/get_voice"

payload = { "voice_type": "all" }
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJHcm91cE5hbWUiOiJUaGFuaCBMdXUiLCJVc2VyTmFtZSI6InRoYW5obHV1aG4yOEBnbWFpbC5jb20iLCJBY2NvdW50IjoiIiwiU3ViamVjdElEIjoiMTk5NDk1OTU2MzE5OTA5MTUxOCIsIlBob25lIjoiIiwiR3JvdXBJRCI6IjE5OTQ5NTk1NjMxOTA3MDcwMDYiLCJQYWdlTmFtZSI6IiIsIk1haWwiOiJ0aGFuaGx1dWhuMjhAZ21haWwuY29tIiwiQ3JlYXRlVGltZSI6IjIwMjUtMTItMTEgMTg6MTY6MzIiLCJUb2tlblR5cGUiOjEsImlzcyI6Im1pbmltYXgifQ.DV_o9TWvDTdOVqv9FO3JzxtV5BPQDZuyLZw6GfNUdhYjz_rWs9jp6HozqASJM4F3Xq9U5opzM0kDtzz9fPnnXXe2cP-B8mDJVXWZLKrIQZ_N8EkpES2KbmWuQB6RCXRXq91BOGwIRo7i_Kc-P85yxG5baWZdqBqHYcy68D3RsDn5mnnj9kTqaPeCcKNO81mk3q7vDqt07RpZPBeB10whi3Tl3fzX5s5ukGncODROqAymcluTGMNoBkP-4QN6--0X9sxaH-OJrc1e0IsjyB7Bb_IaP_kjUOVgu3GeLnWg7j9zotyB0nbnVpx0FvsVZcLsISQN0OMl4F4Fxqwrs0pbtQ"
}

response = requests.post(url, json=payload, headers=headers)

print(response.text)