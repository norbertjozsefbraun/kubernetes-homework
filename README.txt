Kubernetes homework - R89TY7 - 7.3 feladat: a hibatűrés magyarázata
===================================================================

1) What is the role of a Deployment?
   Deklaratívan leírja a kívánt állapotot (image, replikaszám), ReplicaSeteket kezel, és ezekkel végzi a rolling update-et és a rollbacket.

2) What is the role of a ReplicaSet?
   Biztosítja, hogy mindig a megadott számú, a selectornak megfelelő pod fusson, és pótolja a hiányzókat.

3) What is the role of a Service?
   Stabil virtuális IP-t és DNS-nevet ad a változó podoknak, és elosztja köztük a forgalmat (csak a Ready podokra).

4) Why does deleting a Pod not permanently break the application?
   A ReplicaSet azonnal új podot hoz létre, közben a Service a megmaradt replikákra küldi a kéréseket. A kliensek a Service DNS-nevet használják, így semmit nem kell átállítani.

5) What happens to the HPA replica count when a Python Pod is deleted?
   Nem változik: a HPA a Deployment replicas mezőjét állítja, amit a pod törlése nem módosít, így a ReplicaSet ugyanannyi podot állít vissza.

Megfigyelt eredmények:
   Törölt Python pod : python-backend-d8b97697-9qqk8
   Helyettesítő pod  : python-backend-d8b97697-82z7k
   Törölt Nginx pod  : nginx-frontend-67964d886d-xjg5z
   Helyettesítő pod  : nginx-frontend-67964d886d-wc5l9
   Az alkalmazás a Python pod törlése után is elérhető volt az Nginxen keresztül: igen
   A frontend az Nginx pod törlése után újra elérhetővé vált: igen, néhány másodperc múlva
