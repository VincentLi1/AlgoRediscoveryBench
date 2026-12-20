C     SMALLEST ENDING VALUE FOR EACH ATTAINABLE LENGTH.
      DIMENSION IA(4,4000),IP(4000),IT(4000)
      READ 1,N
    1 FORMAT (4I5)
      M=0
      DO 30 I=1,N
      READ 1,(IA(K,I),K=1,4)
      L=1
      IR=M+1
    4 IF (L-IR) 5,15,15
    5 J=(L+IR)/2
      IX=IT(J)
      DO 8 K=1,4
      IF (IA(K,IX)-IA(K,I)) 10,8,12
    8 CONTINUE
      GO TO 12
   10 L=J+1
      GO TO 4
   12 IR=J
      GO TO 4
   15 IF (L-M) 17,17,16
   16 M=L
   17 IT(L)=I
      IP(I)=0
      IF (L-1) 30,30,20
   20 IP(I)=IT(L-1)
   30 CONTINUE
      J=IT(M)
      DO 40 I=1,M
      K=M-I+1
      IT(K)=J-1
   40 J=IP(J)
      PRINT 50,(IT(I),I=1,M)
   50 FORMAT (1H ,16I6)
      STOP
