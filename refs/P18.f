      DIMENSION IH(1500),IR(1500),IM(1500),IS(1500),IO(1500)
      DIMENSION IV(1500),IU(1500),IN(1500),IP(1500),IG(1500)
      READ 1,N,M
    1 FORMAT (2I5)
      DO 2 I=1,N
      IH(I)=0
      IR(I)=0
    2 IM(I)=0
      DO 4 I=1,M
      READ 1,J,K
      J=J+1
      K=K+1
      IU(I)=J
      IV(I)=K
      IN(I)=IH(J)
      IP(I)=IR(K)
      IH(J)=I
    4 IR(K)=I
C     FINISHING ORDER BY DEPTH FIRST SEARCH.
      NT=0
      DO 24 I=1,N
      IF (IM(I)) 24,10,24
   10 L=1
      IS(1)=I
   11 J=IS(L)
      IM(J)=1
   12 K=IH(J)
      IF (K) 16,16,13
   13 IH(J)=IN(K)
      IVV=IV(K)
      IF (IM(IVV)) 12,14,12
   14 L=L+1
      IS(L)=IVV
      GO TO 11
   16 NT=NT+1
      IO(NT)=J
      L=L-1
      IF (L) 24,24,11
   24 CONTINUE
C     VISIT THE REVERSED GRAPH IN REVERSE FINISHING ORDER.
      NG=0
      DO 40 I=1,N
      K=N-I+1
      J=IO(K)
      IF (IM(J)-1) 40,25,40
   25 NG=NG+1
      L=1
      IS(1)=J
      IM(J)=NG+1
      NS=0
   26 J=IS(L)
      L=L-1
      NS=NS+1
      IG(NS)=J-1
      K=IR(J)
   27 IF (K) 33,33,28
   28 IVV=IU(K)
      IF (IM(IVV)-1) 31,29,31
   29 L=L+1
      IS(L)=IVV
      IM(IVV)=NG+1
   31 K=IP(K)
      GO TO 27
   33 IF (L) 35,35,26
   35 PRINT 37,NS
      PRINT 37,(IG(K),K=1,NS)
   37 FORMAT (1H ,16I6)
   40 CONTINUE
      STOP
