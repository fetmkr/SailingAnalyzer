# 경기정 ESP32 시험용 펌웨어

거리 시험에 사용한 세 버전을 보존한다. 현재 보드에 올리기 전에 [핀맵](../kicad/support/docs/module-pinmap.md)과 SD 카드, 워치독, 센서 핀 설정을 대조한다. 이 코드는 C42용으로 포팅하지 않았다.

- [ESP-IDF 버전](firmware-idf/)은 [RAK 버전](firmware-rak/)의 헤더를 함께 사용한다. 두 폴더의 상대 위치를 유지한다.
- [초기 버전](firmware/)과 [통신 규약](PROTOCOL.md)도 함께 보관한다.

## 로컬 설정과 검사

ESP-IDF 또는 RAK 버전을 빌드할 때 [secrets.example.h](firmware-rak/include/secrets.example.h)를 같은 폴더에 secrets.h로 복사하고 보드용 와이파이 비밀번호 SAIL_AP_PASS를 설정한다. 기존 secrets.h가 있으면 그대로 사용한다. 이 파일은 Git에서 제외된다.

이 폴더에서 `bash tools/verify-range.sh`를 실행하면 장치 연결 없이 패킷, 기록 내보내기와 펌웨어 로직을 검사할 수 있다.
