C     SHORTEST AUGMENTING PATHS IN LAYERS.
      DIMENSION IH(1000),ID(1000),IM(1000),IL(1000),IQ(1000)
      DIMENSION IV(2000),IN(2000),IC(1000),IS(1000)
      READ 1,N,NR,M
    1 FORMAT (3I5)
      DO 2 I=1,N
      IH(I)=0
    2 IL(I)=0
      DO 3 I=1,NR
    3 IM(I)=0
      IF (M) 99,99,4
    4 DO 5 I=1,M
      READ 1,J,K
      J=J+1
      IV(I)=K+1
      IN(I)=IH(J)
    5 IH(J)=I
   10 NT=0
      MD=N+1
      DO 12 I=1,N
      IC(I)=IH(I)
      ID(I)=N+1
      IF (IL(I)) 12,11,12
   11 NT=NT+1
      IQ(NT)=I
      ID(I)=0
   12 CONTINUE
      L=0
   13 L=L+1
      IF (L-NT) 14,14,25
   14 J=IQ(L)
      IF (ID(J)-MD) 15,25,25
   15 K=IH(J)
   16 IF (K) 13,13,17
   17 IT=IV(K)
      IX=IM(IT)
      IF (IX) 18,18,19
   18 MD=ID(J)+1
      GO TO 21
   19 IF (ID(IX)-N) 21,21,20
   20 NT=NT+1
      IQ(NT)=IX
      ID(IX)=ID(J)+1
   21 K=IN(K)
      GO TO 16
   25 IF (MD-N) 26,26,60
   26 DO 55 I=1,N
      IF (IL(I)) 55,27,55
   27 L=1
      IS(1)=I
   28 J=IS(L)
      K=IC(J)
      IF (K) 29,29,31
   29 ID(J)=N+1
      L=L-1
      IF (L) 55,55,28
   31 IC(J)=IN(K)
      IT=IV(K)
      IX=IM(IT)
      IF (IX) 38,38,32
   32 IF (ID(IX)-ID(J)-1) 28,33,28
   33 L=L+1
      IS(L)=IX
      GO TO 28
   38 IF (ID(J)+1-MD) 28,40,28
   40 J=IS(L)
      IX=IL(J)
      IL(J)=IT
      IM(IT)=J
      IT=IX
      L=L-1
      IF (L) 55,55,40
   55 CONTINUE
      GO TO 10
   60 DO 65 I=1,N
      IF (IL(I)) 65,65,63
   63 J=I-1
      K=IL(I)-1
      PRINT 64,J,K
   64 FORMAT (1H ,2I6)
   65 CONTINUE
   99 STOP
