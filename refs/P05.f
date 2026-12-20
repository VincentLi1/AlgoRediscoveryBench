C     SHORTEST LINEAR RECURRENCE. USE BALANCED RESIDUES.
      DIMENSION IA(512),IC(513),IB(513),IT(513)
      READ 1,N
    1 FORMAT (I5)
      IF (N) 99,99,2
    2 DO 4 I=1,N
      READ 1,J
      IF (J-128) 4,4,3
    3 J=J-257
    4 IA(I)=J
      DO 5 I=1,513
      IC(I)=0
    5 IB(I)=0
      IC(1)=1
      IB(1)=1
      L=0
      M=1
      IZ=1
      LB=0
      DO 60 I=1,N
      ID=IA(I)
      IF (L) 14,14,10
   10 DO 12 J=1,L
      K=I-J
      IX=ID+IC(J+1)*IA(K)
      IX=IX-257*(IX/257)+385
   12 ID=IX-257*(IX/257)-128
   14 IF (ID) 16,55,16
C     FIND THE QUOTIENT ID/IZ IN THE PRIME FIELD.
   16 DO 20 J=1,257
      IQ=J-129
      IX=IQ*IZ-ID
      IF (IX-257*(IX/257)) 20,21,20
   20 CONTINUE
   21 LL=L+1
      DO 22 J=1,LL
   22 IT(J)=IC(J)
      LM=LB+1
      DO 25 J=1,LM
      K=J+M
      IX=IC(K)-IQ*IB(J)
      IX=IX-257*(IX/257)+385
   25 IC(K)=IX-257*(IX/257)-128
      IF (L+L-I) 30,55,55
   30 LB=L
      L=I-L
      DO 35 J=1,LL
   35 IB(J)=IT(J)
      IZ=ID
      M=1
      GO TO 60
   55 M=M+1
   60 CONTINUE
      IF (L) 99,99,61
   61 DO 65 J=1,L
      IX=-IC(J+1)
      IF (IX) 63,65,65
   63 IX=IX+257
   65 IA(J)=IX
      PRINT 70,(IA(J),J=1,L)
   70 FORMAT (1H ,16I5)
   99 STOP
