C     MERGE BY X, THEN COMBINE ADJACENT BLOCKS IN Y ORDER.
      DIMENSION X(2500),Y(2500),IP(2500),IT(2500),IS(2500)
      DIMENSION XA(2500)
      READ 1,N
    1 FORMAT (2I5)
      DO 2 I=1,N
      READ 1,J,K
      X(I)=J
      Y(I)=K
    2 IP(I)=I
      D=9000000.
      DO 80 IM=1,2
      L=1
    3 IF (L-N) 4,78,78
    4 IL=1
    5 MID=IL+L
      IF (MID-N) 6,6,70
    6 IR=MID+L-1
      IF (IR-N) 8,8,7
    7 IR=N
    8 I=IL
      J=MID
      DO 20 K=IL,IR
      IF (I-MID) 10,15,15
   10 IF (J-IR) 11,11,14
   11 IU=IP(I)
      IV=IP(J)
      IF (IM-1) 12,12,13
   12 IF (X(IU)-X(IV)) 14,14,15
   13 IF (Y(IU)-Y(IV)) 14,14,15
   14 IT(K)=IP(I)
      I=I+1
      GO TO 20
   15 IT(K)=IP(J)
      J=J+1
   20 CONTINUE
      NS=0
      DO 50 K=IL,IR
      IU=IT(K)
      IP(K)=IU
      IF (IM-1) 50,50,22
   22 DX=X(IU)-XA(MID)
      IF (DX*DX-D) 23,50,50
   23 J=NS
   24 IF (J) 42,42,25
   25 IV=IS(J)
      DY=Y(IU)-Y(IV)
      IF (DY*DY-D) 26,42,42
   26 DX=X(IU)-X(IV)
      DD=DX*DX+DY*DY
      IF (DD-D) 27,30,30
   27 D=DD
      IA=IU-1
      IB=IV-1
      IF (D) 90,90,30
   30 J=J-1
      GO TO 24
   42 NS=NS+1
      IS(NS)=IU
   50 CONTINUE
      IL=IR+1
      GO TO 5
   70 L=L+L
      GO TO 3
   78 DO 79 I=1,N
      J=IP(I)
   79 XA(I)=X(J)
   80 CONTINUE
   90 PRINT 91,IA,IB
   91 FORMAT (1H ,2I5)
      STOP
