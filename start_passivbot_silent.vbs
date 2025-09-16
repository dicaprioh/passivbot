' PassivBot 백그라운드 서비스 시작 (완전 숨김 모드)
' 이 스크립트는 터미널 창을 전혀 표시하지 않고 서비스를 시작합니다

On Error Resume Next

Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

' 현재 스크립트 경로 가져오기
Dim scriptPath, workingDir, pythonPath, servicePath
scriptPath = fso.GetParentFolderName(WScript.ScriptFullName)
workingDir = scriptPath
pythonPath = "C:\Users\dicap\anaconda3\python.exe"
servicePath = workingDir & "\background_service_manager.py"

' 필수 파일 존재 확인
If Not fso.FileExists(pythonPath) Then
    WshShell.Popup "Python 실행 파일을 찾을 수 없습니다:" & vbCrLf & pythonPath, 10, "오류", 16
    WScript.Quit 1
End If

If Not fso.FileExists(servicePath) Then
    WshShell.Popup "서비스 매니저 파일을 찾을 수 없습니다:" & vbCrLf & servicePath, 10, "오류", 16
    WScript.Quit 1
End If

' 백그라운드 서비스 매니저 실행 (완전 숨김)
Dim command
command = """" & pythonPath & """ """ & servicePath & """"

' 0 = 완전 숨김 모드로 실행
Dim returnCode
returnCode = WshShell.Run(command, 0, False)

If Err.Number <> 0 Then
    WshShell.Popup "서비스 시작 중 오류가 발생했습니다:" & vbCrLf & Err.Description, 10, "오류", 16
    WScript.Quit 1
End If

' 성공 메시지 (옵션 - 필요시 주석 해제)
' WshShell.Popup "PassivBot 서비스가 백그라운드에서 시작되었습니다!" & vbCrLf & vbCrLf & "메인 페이지: http://localhost:8501", 5, "PassivBot", 64

' 서비스 시작 대기
WScript.Sleep 5000

' 브라우저에서 메인 페이지 열기
WshShell.Run "http://localhost:8501", 1, False
