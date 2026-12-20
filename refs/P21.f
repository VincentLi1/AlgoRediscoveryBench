C     WEIGHTED FOREST WITH PATH HALVING.
      DIMENSION IP(8000),IZ(8000)
      READ 1,N,M
    1 FORMAT (3I5)
      DO 2 I=1,N
      IP(I)=I
    2 IZ(I)=1
      DO 30 L=1,M
      READ 1,K,I,J
      I=I+1
      J=J+1
    3 IT=IP(I)
      IF (IT-I) 4,5,4
    4 IP(I)=IP(IT)
      I=IP(I)
      GO TO 3
    5 JT=IP(J)
      IF (JT-J) 6,7,6
    6 IP(J)=IP(JT)
      J=IP(J)
      GO TO 5
    7 IF (K) 20,10,20
   10 IF (I-J) 11,30,11
   11 IF (IZ(I)-IZ(J)) 12,14,14
   12 IP(I)=J
      IZ(J)=IZ(J)+IZ(I)
      GO TO 30
   14 IP(J)=I
      IZ(I)=IZ(I)+IZ(J)
      GO TO 30
   20 K=0
      IF (I-J) 23,22,23
   22 K=1
   23 PRINT 24,K
   24 FORMAT (1H ,I2)
   30 CONTINUE
      STOP
