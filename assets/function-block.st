FUNCTION_BLOCK ExampleEdge
VAR_INPUT
    Signal : BOOL;     (* 검출 대상 입력 *)
END_VAR
VAR_OUTPUT
    Pulse : BOOL;      (* 상승엣지 펄스 *)
END_VAR
VAR
    Edge : R_TRIG;     (* Standard.lib 인스턴스 *)
END_VAR
Edge(S1 := Signal);
Pulse := Edge.Q0;
