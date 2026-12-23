FUNCTION ClampExample : INT
VAR_INPUT
    Value : INT;       (* 입력값 *)
    Lower : INT;       (* 하한 *)
    Upper : INT;       (* 상한 *)
END_VAR
(* 예시: Lower <= Upper 전제. 대상 프로젝트 편집 형식 및 컴파일 확인 필요. *)
ClampExample := LIMIT(Lower, Value, Upper);
END_FUNCTION
