C     REFLECT CENTERS IN THE RIGHTMOST PALINDROME.
      DIMENSION IS(6000),IL(12000)
      READ 1,N
    1 FORMAT (I5)
      DO 2 I=1,N
    2 READ 1,IS(I)
      M=N+N-1
      IR=0
      IC=0
      DO 20 I=1,M
      K=I-2*(I/2)
      IF (IR-I) 6,6,4
    4 J=IC+IC-I
      K=IL(J)
      IF (I+K-IR) 18,6,5
    5 K=IR-I
    6 L=(I-K)/2
      J=(I+K)/2+1
      IF (L) 14,14,7
    7 IF (J-N) 8,8,14
    8 IF (IS(L)-IS(J)) 14,10,14
   10 K=K+2
      GO TO 6
   14 IF (I+K-IR) 18,18,16
   16 IR=I+K
      IC=I
   18 IL(I)=K
   20 CONTINUE
      PRINT 21,(IL(I),I=1,M)
   21 FORMAT (1H ,16I6)
      STOP
