from django.db import models

# Create your models here.
# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Acte(models.Model):
    id = models.BigAutoField(primary_key=True)
    libelle = models.CharField(max_length=200)
    categorie = models.CharField(max_length=150, blank=True, null=True)
    prix_base = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'acte'


class AgendaMensuel(models.Model):
    id = models.BigAutoField(primary_key=True)
    medecin = models.ForeignKey('Medecin', models.DO_NOTHING)
    mois = models.CharField(max_length=9)
    annee = models.IntegerField()
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'agenda_mensuel'
        unique_together = (('medecin', 'mois', 'annee'),)


class Antecedent(models.Model):
    id = models.BigAutoField(primary_key=True)
    patient = models.ForeignKey('Patient', models.DO_NOTHING)
    nom = models.CharField(max_length=255, blank=True, null=True)
    categorie = models.CharField(max_length=150, blank=True, null=True)
    niveau_de_risque = models.CharField(max_length=6, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'antecedent'


class CabinetMedical(models.Model):
    id = models.BigAutoField(primary_key=True)
    nom = models.CharField(max_length=150)
    nom_medecin = models.CharField(max_length=150, blank=True, null=True)
    logo = models.CharField(max_length=255, blank=True, null=True)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    telephone1 = models.CharField(max_length=30, blank=True, null=True)
    telephone2 = models.CharField(max_length=30, blank=True, null=True)
    site_web = models.CharField(max_length=150, blank=True, null=True)
    instagram = models.CharField(max_length=100, blank=True, null=True)
    facebook = models.CharField(max_length=100, blank=True, null=True)
    email = models.CharField(max_length=150, blank=True, null=True)
    slogan = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cabinet_medical'


class Certificat(models.Model):
    id = models.BigAutoField(primary_key=True)
    dossier = models.ForeignKey('DossierMedical', models.DO_NOTHING, blank=True, null=True)
    date_debut = models.DateField(blank=True, null=True)
    date_fin = models.DateField(blank=True, null=True)
    duree = models.IntegerField(blank=True, null=True)
    note_medecin = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'certificat'


class Charge(models.Model):
    id = models.BigAutoField(primary_key=True)
    cabinet = models.ForeignKey(CabinetMedical, models.DO_NOTHING)
    titre = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    date_charge = models.DateTimeField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'charge'


class Consultation(models.Model):
    id = models.BigAutoField(primary_key=True)
    dossier = models.ForeignKey('DossierMedical', models.DO_NOTHING)
    date_consultation = models.DateTimeField()
    statut = models.CharField(max_length=8, blank=True, null=True)
    observation_medecin = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'consultation'


class DetailJournee(models.Model):
    id = models.BigAutoField(primary_key=True)
    agenda = models.ForeignKey(AgendaMensuel, models.DO_NOTHING)
    date_jour = models.DateField()
    heure_debut_travail = models.TimeField(blank=True, null=True)
    heure_fin_travail = models.TimeField(blank=True, null=True)
    etat_jour = models.CharField(max_length=8, blank=True, null=True)
    commentaire = models.CharField(max_length=255, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'detail_journee'


class DocumentMedical(models.Model):
    id = models.BigAutoField(primary_key=True)
    dossier = models.ForeignKey('DossierMedical', models.DO_NOTHING)
    consultation = models.ForeignKey(Consultation, models.DO_NOTHING, blank=True, null=True)
    type_document = models.CharField(max_length=10, blank=True, null=True)
    titre = models.CharField(max_length=200, blank=True, null=True)
    nom_fichier = models.CharField(max_length=255, blank=True, null=True)
    chemin_fichier = models.CharField(max_length=500)
    taille_octets = models.BigIntegerField(blank=True, null=True)
    date_document = models.DateTimeField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'document_medical'


class DossierMedical(models.Model):
    id = models.BigAutoField(primary_key=True)
    patient = models.ForeignKey('Patient', models.DO_NOTHING)
    medecin = models.ForeignKey('Medecin', models.DO_NOTHING, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'dossier_medical'


class Facture(models.Model):
    id = models.BigAutoField(primary_key=True)
    consultation = models.ForeignKey(Consultation, models.DO_NOTHING, blank=True, null=True)
    date_facture = models.DateField()
    total_facture = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total_paye = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    reste = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    statut = models.CharField(max_length=9, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'facture'


class InterventionMedecin(models.Model):
    id = models.BigAutoField(primary_key=True)
    consultation = models.ForeignKey(Consultation, models.DO_NOTHING)
    acte = models.ForeignKey(Acte, models.DO_NOTHING, blank=True, null=True)
    prix_patient = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    num_dent = models.IntegerField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'intervention_medecin'


class ListeAttente(models.Model):
    id = models.BigAutoField(primary_key=True)
    nom = models.CharField(max_length=150, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'liste_attente'


class Logs(models.Model):
    id = models.BigAutoField(primary_key=True)
    utilisateur = models.ForeignKey('Utilisateur', models.DO_NOTHING, blank=True, null=True)
    date_log = models.DateTimeField(blank=True, null=True)
    entite_attribue = models.CharField(max_length=100, blank=True, null=True)
    action = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'logs'


class Medecin(models.Model):
    id = models.OneToOneField('Staff', models.DO_NOTHING, db_column='id', primary_key=True)
    specialite = models.CharField(max_length=150, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'medecin'


class Medicament(models.Model):
    id = models.BigAutoField(primary_key=True)
    nom = models.CharField(max_length=200)
    laboratoire = models.CharField(max_length=150, blank=True, null=True)
    type_medicament = models.CharField(max_length=100, blank=True, null=True)
    forme = models.CharField(max_length=9, blank=True, null=True)
    remboursable = models.IntegerField(blank=True, null=True)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'medicament'


class Notification(models.Model):
    id = models.BigAutoField(primary_key=True)
    utilisateur = models.ForeignKey('Utilisateur', models.DO_NOTHING)
    titre = models.CharField(max_length=200, blank=True, null=True)
    message = models.TextField()
    date_notification = models.DateTimeField(blank=True, null=True)
    priorite = models.CharField(max_length=7, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'notification'


class Ordonnance(models.Model):
    id = models.BigAutoField(primary_key=True)
    dossier = models.ForeignKey(DossierMedical, models.DO_NOTHING, blank=True, null=True)
    consultation = models.ForeignKey(Consultation, models.DO_NOTHING, blank=True, null=True)
    date_ordo = models.DateField()
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ordonnance'


class Patient(models.Model):
    id = models.BigAutoField(primary_key=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField(blank=True, null=True)
    sexe = models.CharField(max_length=1, blank=True, null=True)
    telephone = models.CharField(max_length=40, blank=True, null=True)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    num_affiliation = models.CharField(max_length=50, blank=True, null=True)
    etat_civil = models.CharField(max_length=11, blank=True, null=True)
    assurance = models.CharField(max_length=8, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'patient'


class PlageHoraire(models.Model):
    id = models.BigAutoField(primary_key=True)
    detail_journee = models.ForeignKey(DetailJournee, models.DO_NOTHING)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    disponible = models.IntegerField()
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'plage_horaire'


class Prescription(models.Model):
    id = models.BigAutoField(primary_key=True)
    ordonnance = models.ForeignKey(Ordonnance, models.DO_NOTHING)
    medicament = models.ForeignKey(Medicament, models.DO_NOTHING, blank=True, null=True)
    quantite = models.IntegerField(blank=True, null=True)
    frequence = models.CharField(max_length=100, blank=True, null=True)
    duree_en_jours = models.IntegerField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'prescription'


class Rdv(models.Model):
    id = models.BigAutoField(primary_key=True)
    patient = models.ForeignKey(Patient, models.DO_NOTHING, blank=True, null=True)
    detail_journee = models.ForeignKey(DetailJournee, models.DO_NOTHING, blank=True, null=True)
    liste_attente = models.ForeignKey(ListeAttente, models.DO_NOTHING, blank=True, null=True)
    date_rdv = models.DateField()
    heure = models.TimeField(blank=True, null=True)
    motif = models.CharField(max_length=255, blank=True, null=True)
    statut = models.CharField(max_length=8, blank=True, null=True)
    note_medecin = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rdv'


class Revenu(models.Model):
    id = models.BigAutoField(primary_key=True)
    cabinet = models.ForeignKey(CabinetMedical, models.DO_NOTHING)
    titre = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    date_revenu = models.DateTimeField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'revenu'


class Role(models.Model):
    id = models.BigAutoField(primary_key=True)
    libelle = models.CharField(max_length=10)
    privileges = models.CharField(max_length=255, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'role'


class Secretaire(models.Model):
    id = models.OneToOneField('Staff', models.DO_NOTHING, db_column='id', primary_key=True)
    num_cnss = models.CharField(max_length=100, blank=True, null=True)
    commission = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'secretaire'


class SituationFinanciere(models.Model):
    id = models.BigAutoField(primary_key=True)
    dossier = models.OneToOneField(DossierMedical, models.DO_NOTHING)
    medecin = models.ForeignKey(Medecin, models.DO_NOTHING, blank=True, null=True)
    total_des_actes = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total_paye = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    credit = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    statut = models.CharField(max_length=10, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'situation_financiere'


class Staff(models.Model):
    id = models.OneToOneField('Utilisateur', models.DO_NOTHING, db_column='id', primary_key=True)
    salaire = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    prime = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    date_recrutement = models.DateField(blank=True, null=True)
    solde_conge = models.IntegerField(blank=True, null=True)
    cabinet = models.ForeignKey(CabinetMedical, models.DO_NOTHING, blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'staff'


class Statistique(models.Model):
    id = models.BigAutoField(primary_key=True)
    cabinet = models.ForeignKey(CabinetMedical, models.DO_NOTHING)
    nom = models.CharField(max_length=150, blank=True, null=True)
    categorie = models.CharField(max_length=9, blank=True, null=True)
    chiffre = models.DecimalField(max_digits=14, decimal_places=2, blank=True, null=True)
    date_calcul = models.DateField(blank=True, null=True)
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'statistique'


class Utilisateur(models.Model):
    id = models.BigAutoField(primary_key=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.CharField(unique=True, max_length=150)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    cin = models.CharField(unique=True, max_length=32, blank=True, null=True)
    tel = models.CharField(max_length=40, blank=True, null=True)
    sexe = models.CharField(max_length=5, blank=True, null=True)
    login = models.CharField(unique=True, max_length=64)
    mot_de_passe = models.CharField(max_length=255)
    date_naissance = models.DateField(blank=True, null=True)
    last_login = models.DateTimeField(blank=True, null=True)
    actif = models.IntegerField()
    date_creation = models.DateTimeField(blank=True, null=True)
    date_modification = models.DateTimeField(blank=True, null=True)
    cree_par = models.CharField(max_length=100, blank=True, null=True)
    modifie_par = models.CharField(max_length=100, blank=True, null=True)
    role = models.ForeignKey(Role, models.DO_NOTHING, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'utilisateur'
