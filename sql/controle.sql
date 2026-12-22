-- Un enregistrement par site et par mois. Les trois tables sont chargées depuis data/.
CREATE VIEW Rejets AS
SELECT Code, Mois, 'Doublon' AS Motif FROM Production GROUP BY Code,Mois HAVING COUNT(*) > 1
UNION ALL SELECT Code, Mois,'Couple manquant' FROM Sites CROSS JOIN Calendrier
  WHERE NOT EXISTS (SELECT 1 FROM Production p WHERE p.Code=Sites.Code AND p.Mois=Calendrier.Mois)
UNION ALL SELECT Code,Mois,'Clé inconnue' FROM Production
  WHERE Code NOT IN (SELECT Code FROM Sites) OR Mois NOT IN (SELECT Mois FROM Calendrier)
UNION ALL SELECT Code,Mois,'Volume ou énergie' FROM Production
  WHERE Tonnes<=0 OR KWh<0 OR CibleKWh<=0
UNION ALL SELECT Code,Mois,'Matière' FROM Production WHERE Matiere<=0 OR Recyclee NOT BETWEEN 0 AND Matiere
UNION ALL SELECT Code,Mois,'Checklist' FROM Production
  WHERE Prevus<=0 OR Realises NOT BETWEEN 0 AND Prevus OR Conformes NOT BETWEEN 0 AND Realises
UNION ALL SELECT Code,Mois,'Montants' FROM Production WHERE GainsValides<0 OR GainsAttendus<=0;

-- Les taux sont recalculés après agrégation. Une petite usine n'a pas le poids d'une grande.
CREATE VIEW Indicateurs AS
SELECT Campagne, Usine,
       SUM(Tonnes) AS VolumeT,
       SUM(KWh)*1.0/NULLIF(SUM(Tonnes),0) AS KWhParT,
       SUM(KWh)*1.0/NULLIF(SUM(CibleKWh),0)-1 AS Ecart,
       SUM(Realises)*1.0/NULLIF(SUM(Prevus),0) AS Couverture,
       SUM(Conformes)*1.0/NULLIF(SUM(Realises),0) AS Conformite,
       SUM(Recyclee)*1.0/NULLIF(SUM(Matiere),0) AS PartRecyclee,
       SUM(GainsValides) AS GainsEUR, SUM(GainsAttendus) AS ObjectifEUR
  FROM Production JOIN Calendrier USING(Mois) JOIN Sites USING(Code)
 GROUP BY Campagne, Usine;
