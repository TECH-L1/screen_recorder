Portable Screen Recorder
========================

간단하고 가벼운 화면 녹화 프로그램입니다.

설치 및 실행:
1. Python 3.7 이상이 설치되어 있어야 합니다.
2. run.bat 파일을 더블클릭하여 실행하거나
3. 명령창에서 다음 명령어를 실행:
   pip install -r requirements.txt
   python screen_recorder.py

기능:
- 전체 화면 녹화
- 실시간 녹화/일시정지/중지 제어
- FPS 설정 (10-60)
- MP4/AVI 형식으로 저장
- 녹화 시간 표시
- 간단하고 직관적인 GUI

사용법:
1. FPS 설정 (기본값: 20)
2. 출력 파일 경로 설정 (Browse 버튼 클릭)
3. "Start Recording" 버튼으로 녹화 시작
4. "Pause" 버튼으로 일시정지/재개
5. "Stop" 버튼으로 녹화 종료 및 파일 저장

주의사항:
- 녹화 중에는 프로그램을 종료하지 마세요
- 충분한 디스크 공간을 확보하세요
- 고해상도 화면에서는 파일 크기가 클 수 있습니다

필요한 라이브러리:
- opencv-python: 비디오 처리
- pyautogui: 화면 캡처
- numpy: 배열 처리
- Pillow: 이미지 처리
- tkinter: GUI (Python 기본 포함)