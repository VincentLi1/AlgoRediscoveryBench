C     RADIX TWO TRANSFORM OVER THE FIELD OF 257 ELEMENTS.
      DIMENSION IA(256,3),IW(257)
      READ 1,N,M
    1 FORMAT (2I5)
      NT=N+M-1
      L=1
    2 IF (L-NT) 3,4,4
    3 L=L+L
      GO TO 2
    4 DO 7 J=1,2
      NU=N
      IF (J-1) 6,6,5
    5 NU=M
    6 DO 7 I=1,L
      K=0
      IF (I-NU) 8,8,7
    8 READ 1,K
      IF (K-128) 7,7,9
    9 K=K-257
    7 IA(I,J)=K
      IW(1)=1
      DO 11 I=2,257
      IX=3*IW(I-1)+642
   11 IW(I)=IX-257*(IX/257)-128
      DO 60 J=1,3
      IF (J-3) 15,12,12
   12 DO 14 I=1,L
      IX=IA(I,1)*IA(I,2)
      IX=IX-257*(IX/257)+385
   14 IA(I,3)=IX-257*(IX/257)-128
   15 K=1
      DO 25 I=1,L
      IF (I-K) 16,17,17
   16 IT=IA(K,J)
      IA(K,J)=IA(I,J)
      IA(I,J)=IT
   17 IH=L/2
   18 IF (IH) 25,25,19
   19 IF (K-IH) 23,23,20
   20 K=K-IH
      IH=IH/2
      GO TO 18
   23 K=K+IH
   25 CONTINUE
      IH=1
   30 IF (IH-L) 31,60,60
   31 IL=IH+IH
      IS=256/IL
      DO 50 I=1,IH
      IP=IS*(I-1)
      IF (J-3) 34,33,33
   33 IP=256-IP
   34 IC=IW(IP+1)
      DO 50 K=I,L,IL
      IK=K+IH
      IX=IC*IA(IK,J)
      IX=IX-257*(IX/257)
      IY=IA(K,J)+IX+642
      IZ=IA(K,J)-IX+642
      IA(K,J)=IY-257*(IY/257)-128
   50 IA(IK,J)=IZ-257*(IZ/257)-128
      IH=IL
      GO TO 30
   60 CONTINUE
      DO 70 I=1,NT
      IX=IA(I,3)
      K=L
   62 IF (K-1) 69,69,63
   63 IF (IX-2*(IX/2)) 64,65,64
   64 IX=IX+257
   65 IX=IX/2
      K=K/2
      GO TO 62
   69 IX=IX+257
   70 IA(I,1)=IX-257*(IX/257)
      PRINT 80,(IA(I,1),I=1,NT)
   80 FORMAT (1H ,16I5)
      STOP
