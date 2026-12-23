# Bachmann PLC 자주 묻는 질문

## SolutionCenter의 System Monitoring → Tasks에서 State는 무엇을 뜻하나요?

**검색어**: 태스크 상태, Task State, Status, READY, PEND, PEND+T, DELAY, SUSPEND  
**적용 범위**: Bachmann M200 / M-Base V5.00에서 표시되는 VxWorks 태스크 상태 기호

State는 화면을 조회한 순간의 상태를 나타낸다.

| State | 의미 |
|---|---|
| READY | 실행 가능한 상태. CPU를 배정받으면 실행한다. |
| PEND | 세마포어나 메시지 등 필요한 자원 또는 이벤트를 기다린다. |
| PEND+T | 제한시간을 두고 기다린다. 자원이 준비되거나 시간이 만료되면 대기가 끝난다. |
| DELAY | 지정한 시간이 지나기를 기다린다. |
| SUSPEND | 실행이 정지되어 있다. 재개해야 실행할 수 있다. |
| PEND+S / DELAY+S | 자원 대기 또는 시간 대기에 실행 정지가 함께 적용되어 있다. 대기가 끝나도 정지를 해제해야 실행할 수 있다. |
| PEND+S+T | 제한시간이 있는 자원 대기에 실행 정지가 함께 적용되어 있다. |

예를 들어 메시지를 최대 100 ms 기다리는 동안에는 PEND+T로 표시될 수 있다. 메시지가 20 ms에 도착하면 그때 대기가 끝난다. 따라서 PEND+T 표시만으로 타임아웃 오류 발생 여부를 판단할 수 없다.

**근거**

- 상태 기호 정의: [Wind River VxWorks 5.5 Programmer’s Guide, §2.2.2, 표 2-1](https://bitsavers.org/pdf/windRiver/VxWorks-5.5/DOC-14617-ZD-00_Programmers-Guide-5.5_200207.pdf#page=35)
- 태스크 상태(Status)와 마지막 오류 코드(ErrNo)의 구분: [Bachmann M200 M-Base V5.00, §17.9.2.2.3 Task List, 표 2218, 5163쪽](C:/bachmann/docs/EN_M200_M-Base_User-Manual_V5-00.pdf)

## MC220 CPU와 RS204 통신 모듈의 고장을 ST에서 어떻게 확인하나요?

**검색어**: MC220, CPU 고장, CPU 정지, heartbeat, 하트비트, RS204, UART, 통신 모듈 고장, 통신 타임아웃  
**적용 범위**: Bachmann M200 / M-Base V5.00, SolutionCenter V5.00

### MC220 운전 정보와 정지 감시

System Monitoring 설정에서 `CPU time measurement`를 활성화하고 `UTIL_PLC.lib`의 함수를 호출한다.

```iecst
VAR
    cpuInfo         : MSYS_CPUINFO;
    cpuInfoValid    : BOOL;
    cpuRestartCount : UDINT;
END_VAR

cpuInfo := MSys_GetCpuInfo(0);
cpuInfoValid := (cpuInfo.RetCode = 0);
IF cpuInfoValid THEN
    cpuRestartCount := cpuInfo.RestartCount;
END_IF;
```

`RetCode = 0`은 조회 성공을 뜻한다. `RestartCount`는 NVRAM 리셋 이후 기동 횟수이며 재기동 원인은 별도 확인이 필요하다. CPU가 완전히 정지하면 자체 ST도 멈춘다. 정지를 감시하려면 감시 대상 cyclic task에서 하트비트 카운터를 증가시키고 HMI 또는 다른 PLC의 타이머로 변화를 확인한다.

| 외부 감시 결과 | 해석 |
|---|---|
| 변수 읽기에 성공하지만 설정 시간 동안 카운터가 그대로임 | 대상 태스크 실행 또는 변수 갱신 정지 의심 |
| 설정 시간 동안 PLC 변수 읽기 자체가 실패함 | PLC 응답 상실. CPU 정지, 전원 상실, 네트워크 단절 등을 점검 |

### RS204 모듈 오류와 포트별 통신 감시

`MIO_PLC.lib`의 `Mio_GetIdToCard`에 Controller Configuration의 **모듈 번호**를 전달한다. 모듈을 찾지 못하면 `16#80000000`을 반환한다. 유효한 CardId를 얻으면 `Mio_GetError(CardId, 0)`으로 모듈 전체의 현재 오류 비트를 읽는다.

```iecst
VAR
    rs204ModuleNo    : DINT := 5;  (* Use the configured module number. *)
    rs204CardId      : DINT;
    rs204Status      : MIO_RETSTATE;
    rs204DiagValid   : BOOL;
    rs204ModuleFault : BOOL;
    rs204ErrorBits   : DWORD;
END_VAR

rs204CardId := Mio_GetIdToCard(rs204ModuleNo);
rs204DiagValid := FALSE;
IF DINT_TO_DWORD(rs204CardId) <> DWORD#16#80000000 THEN
    rs204Status := Mio_GetError(rs204CardId, 0);
    rs204DiagValid := (rs204Status.RetCode = 0);
    IF rs204DiagValid THEN
        rs204ErrorBits := rs204Status.State;
        rs204ModuleFault := (rs204ErrorBits <> DWORD#0);
    END_IF;
END_IF;
```

HMI는 `rs204DiagValid`를 먼저 확인한다. FALSE이면 ‘진단 불가’로 표시한다. 이때 오류 비트와 고장 플래그는 갱신되지 않는다. TRUE이면 `rs204ModuleFault`로 모듈 오류 유무를 표시하고 `rs204ErrorBits`에서 상세 비트를 확인한다.

상대 장비의 무응답은 포트별로 감시한다. 요청을 보낸 뒤 정해진 시간 내에 유효한 응답을 받지 못하면 해당 포트의 응답 시간 초과로 표시한다. 케이블 단선과 상대 장비 전원 상실도 가능한 원인이다. RS204의 개별 UART 전원 이상 감시는 하드웨어 ER ≥ 120에서 문서화되어 있다.

모듈 번호 5는 예시값이다. 위 코드는 매뉴얼의 함수와 반환형을 확인한 예시이며 대상 장비에서 컴파일하거나 실기 시험하지 않았다.

**근거**

- CPU 정보 구조체, 조회 조건 및 호출 예시. [Bachmann M-Base V5.00 §14.2.3.4.4.6, §14.2.3.4.6.1, 3173쪽 및 3188–3189쪽](C:/bachmann/docs/EN_M200_M-Base_User-Manual_V5-00.pdf)
- 모듈 번호와 CardId, 모듈 오류 상태 조회. [Bachmann M-Base V5.00 §14.2.3.2.7.1, §14.2.3.2.8.3, 2979–2980쪽 및 2983–2984쪽](C:/bachmann/docs/EN_M200_M-Base_User-Manual_V5-00.pdf)
- RS204 UART 전원 이상 감시. [Bachmann M-Base V5.00 §4.9.2.7.2.2, 1096쪽](C:/bachmann/docs/EN_M200_M-Base_User-Manual_V5-00.pdf)
