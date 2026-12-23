PROGRAM ExampleProgram
VAR
    Request : BOOL;     (* 요청 신호 *)
    Timer : TON;        (* Standard.lib 타이머 *)
    Ready : BOOL;       (* 지연 완료 *)
END_VAR
Timer(IN := Request, PT := T#1s);
Ready := Timer.Q;
END_PROGRAM
