;;; MEKHAREKET — Ç-01 click-clack mekanizması için parametrik 2D hareket.
;;; Yükleme: APPLOAD ile bu dosyayı seç veya komut satırına:
;;;   (load "/Users/goktugcici/Desktop/Mobilya-Fabrikasi/scripts/mekanizma_hareket.lsp")
;;; Çalıştırma: MEKHAREKET → açı (0 = kapalı, 90 = açık).
;;; Not: Şematik kinematik modeldir; gerçek link boyları tedarikçiye göre güncellenmelidir.

(defun mh-bar (x1 y1 x2 y2 w / dx dy L nx ny pts)
  (setq dx (- x2 x1) dy (- y2 y1))
  (setq L (sqrt (+ (* dx dx) (* dy dy))))
  (if (= L 0.0) (setq L 1.0))
  (setq nx (* (- (/ dy L)) (/ w 2.0)))
  (setq ny (* (/ dx L) (/ w 2.0)))
  (setq pts (list
    (list (+ x1 nx) (+ y1 ny))
    (list (+ x2 nx) (+ y2 ny))
    (list (- x2 nx) (- y2 ny))
    (list (- x1 nx) (- y1 ny))))
  (command "_.PLINE" (car pts) (cadr pts) (caddr pts) (cadddr pts) "_C")
)

(defun mh-piv (x y r)
  (command "_.CIRCLE" (list x y) r)
)

(defun mh-arc (cx cy r a0 a1 / k a pts)
  (setq pts nil k 0)
  (while (<= k 24)
    (setq a (+ (* pi (/ a0 180.0))
               (* (- (* pi (/ a1 180.0)) (* pi (/ a0 180.0)))
                  (/ k 24.0))))
    (setq pts (cons (list (+ cx (* r (cos a))) (+ cy (* r (sin a)))) pts))
    (setq k (1+ k)))
  (command "_.PLINE")
  (foreach p (reverse pts) (command p))
  (command "")
)

(defun c:MEKHAREKET ( / a ang bx by L x1 y1)
  (setq a (getreal "\nAçı (0 = kapalı, 90 = açık): "))
  (if (null a) (setq a 0.0))
  (if (< a 0.0) (setq a 0.0))
  (if (> a 90.0) (setq a 90.0))
  (setq ang (* pi (/ (- 90.0 a) 180.0)))
  (setq L 430.0 bx 650.0 by 420.0)
  (setq x1 (+ bx (* L (cos ang))))
  (setq y1 (+ by (* L (sin ang))))

  (setvar "CMDECHO" 0)
  (setvar "OSMODE" 0)
  (setvar "CLAYER" "0")

  ;; sabit taban / oturma çerçevesi
  (mh-bar 50 100 900 100 30)
  (mh-bar 100 420 650 420 42)
  (mh-bar 100 100 100 420 26)
  (mh-bar 800 100 600 420 26)
  (mh-bar 600 420 650 420 24)

  ;; dönen sırt
  (mh-bar bx by x1 y1 52)

  ;; pivotlar
  (mh-piv 100 100 10)
  (mh-piv 100 420 10)
  (mh-piv 600 420 10)
  (mh-piv bx by 10)
  (mh-piv 800 100 10)
  (mh-piv x1 y1 8)

  ;; hareket yayı
  (mh-arc bx by L 90.0 (- 90.0 a))

  (setvar "CLAYER" "0")
  (command "_.TEXT" (list (+ bx 680) (+ by 470)) 20 0
           (strcat "AÇI = " (rtos a 2 1) "°  •  KAPALI/AÇIK"))
  (setvar "OSMODE" 1)
  (setvar "CMDECHO" 1)
  (princ (strcat "\nMEKHAREKET: " (rtos a 2 1) "° çizildi."))
  (princ)
)

(princ "\nMEKHAREKET yüklendi. Komut: MEKHAREKET")
(princ)
