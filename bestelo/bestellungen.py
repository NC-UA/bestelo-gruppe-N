from bestelo.rabatte import KundenRabatt, Rabattregel # neu hinzugefügt
from bestelo.produkte import Produkt
from bestelo.kunden import Kunde
from bestelo.fehler import BestellstatusError
from bestelo.zahlung import Zahlungsmittel

class Bestellposition:
    """Hier werden die Position der Bestellung hergestellt"""
    def __init__ (self, produkt: Produkt, menge: int=1) -> None:
     """Hier wird eine Bestellposition mit Menge und Produkt hergestellt"""
     self._produkt = produkt
     self.menge = menge

    @property
    def produkt(self) -> Produkt:
     """Hier wird vom Produkt die Position wiedergegeben"""
     return self._produkt

    @property
    def menge(self) -> int:
     """Hier bekommen wir die aktuelle Menge wieder"""
     return self._menge

    @menge.setter 
    def menge(self, wert:int) -> None:
     """Hier muss die Menge min. 1 sein"""
     if not wert >= 1:
        raise ValueError("Menge muss 1 sein")
     self._menge = wert

    @property
    def netto(self) -> float:
     """Hier wird der Nettopreis der gesamten Bestellung (Position) berechnet"""
     betrag=self._produkt.nettopreis*self.menge
     return round(betrag,2)
    
    @property
    def mwst(self) -> float:
     """Hier wird die Mehrwertsteuer der Bestellung (Position) berechnet"""
     betrag=self.netto*self._produkt.mwst_satz
     return round(betrag,2)

    @property
    def brutto(self) -> float:
     """Hier wird der Bruttopreis der gesamten Bestellung (Position) berechnet"""
     betrag=self.netto+self.mwst
     return round(betrag,2)

    def __str__ (self) -> str:
     """Hier wird dieser kommende Text als print ausgegeben"""

     return(
        f"{self.menge} x {self._produkt.bezeichnung} "
        f"für/je {self._produkt.nettopreis:.2f} €"
        f" = {self.netto:.2f} €"
    )

class Bestellung:
      """Hier wird die komplette Bestellung abgewickelt"""
      _naechste_nummer=0
      def __init__(self, kunde: Kunde, rabattregel:Rabattregel | None=None) ->None: #rabattregel=None hinzugefügt
            """Hier wird eine Bestellung angelegt mit einer fortlaufenden Nummer"""
            if rabattregel is None:         #if-Block hinzugefügt
                rabattregel = KundenRabatt()
            self._rabattregel = rabattregel

            self._nummer= Bestellung._naechste_nummer
            Bestellung._naechste_nummer+=1
            self._kunde= kunde
            self._status= 'offen'
            self._positionen= []

      @property
      def kunde(self)->Kunde:
          """Gibt vom Kunden die die Bestellung zurück"""
          return self._kunde

      @property
      def status(self)->str:
          """Gibt den aktuellen Bestellstatus zurück"""
          return self._status

      @property
      def positionen(self)->list[Bestellposition]:
          """Gibt die Position der Bestellung zurück, als Kontrolle (Kopie)"""
          return self._positionen.copy()

      def hinzufuegen(self, produkt:Produkt, menge: int=1) ->None:
            if self.status !='offen': raise BestellstatusError(self.bestellnummer, "Bestellung ist nicht mehr offen")

            if menge<1:
                raise ValueError("Die Menge muss 1 sein")
            
            for position in self._positionen:
                """Hier wird die Menge erhöht oder ein Produkt zur Bestellung hinzugefügt"""
                if position.produkt==produkt:
                    position.menge+=menge
                    return
            self._positionen.append(Bestellposition(produkt,menge))
    
      @property
      def netto_summe(self) -> float:
            summe=0.0
            """Hier wird die Nettosumme aller im Warenkorb liegende Produkte (Postitionen) berechnet"""
            for position in self._positionen:
                summe+=position.netto
    
            return round(summe,2)
    
      @property
      def brutto_summe(self) -> float:
            """Hier wird die Bruttosumme berechnet (Rabatt(Netto)+Rabatt(MWST))"""
            return round(self.netto_nach_rabatt+self.mwst_betrag,2)
   
      @property #geändert
      def mwst_betrag(self) -> float:
            """Hier wird die MWST berechnet plus der Rabatt wird beachtet"""
            summe=0.0
    
            for position in self._positionen:
                summe+=position.mwst
    
            #return round(summe*(1-self.kunde.rabattsatz()),2) Code aus Phase 1
            return round(summe* (1-self.rabattsatz), 2) #neu hinzugefügt

      @property #Property ohne Setter für Rabattregel hinzugefügt
      def rabattregel(self) -> Rabattregel:
          return self._rabattregel

      @property #neu hinzugefügt
      def rabattsatz(self) -> float:
          return self._rabattregel.rabattsatz(self)
    
      @property #geändert
      def rabatt_betrag(self) -> float:
        """Hier wird ein Rabatt aufgrund des Kundenrabattes berechnet"""
        #return round(self.netto_summe*self.kunde.rabattsatz(),2) Code aus Phase 1
        return round(self._rabattregel.rabatt_betrag(self), 2) #neu hinzugefügt 
    
      @property
      def netto_nach_rabatt(self) -> float:
        """Hier wird die Nettosumme mit dem Rabatt wiedergegeben"""
        return round(self.netto_summe-self.rabatt_betrag,2)

      @property # neu hinzugefügt
      def stueckzahl(self) -> int:
          return sum(position.menge for position in self._positionen) #addiert alle Mengen

      @property
      def bestellnummer(self) -> str:
            """Hier wird die Bestellnummer wiedergegeben"""
            if self._nummer <10:
                return "B-000"+str(self._nummer)
            elif self._nummer <100:
                return "B-00"+str(self._nummer)
            elif self._nummer <1000:
                      return "B-0"+str(self._nummer)
            else:
             return "B-" +str(self._nummer)

      def abschliessen (self) -> None:
          """Hier wird die Bestellung auf abgeschlossen gesetzt"""
          if len (self._positionen)==0:
              raise BestellstatusError(self.bestellnummer, "Bestellung darf nicht leer sein")
          if self.status=="offen":
           self._status='abgeschlossen'

      def bezahlen(self, zahlungsmittel: Zahlungsmittel) -> str:
          """Bezahlt eine abgeschlossene Bestellung."""

          if self.status != "abgeschlossen":
              raise BestellstatusError(
                  self.bestellnummer,
                  "Nur abgeschlossene Bestellungen können bezahlt werden"
              )
          beleg = zahlungsmittel.bezahlen(self.brutto_summe)
          self._status = "bezahlt"
          return beleg 
      
        
    
      
      def __len__(self) -> int:
         """Gibt an wie viele Positionen es gibt"""
         anzahl=0
         for position in  self._positionen:
          anzahl +=1
         return anzahl

      def __str__(self)->str:
          """Zusammenfassung"""
          return (f"Bestellung {self.bestellnummer} ({self.status})"
                  f"für {self.kunde.name}: {len(self)} Position(en),"
                  f"{self.brutto_summe:.2f} € brutto"
                  )