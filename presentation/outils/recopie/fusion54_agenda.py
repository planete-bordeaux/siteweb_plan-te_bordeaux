# DA 54 · parcours « Publier dans l'agenda » (maquette Figma « Planète Bordeaux – Formulaire événements V2 »,
# validée par Annabelle et Cécile le 30 nov. 2026). Pages en français seulement (producteurs) :
#   /proposer-un-evenement      entrée par l'adresse e-mail, conditions d'accès, formulaire en 7 étapes,
#                               aperçu de la fiche publique, confirmation (tout reste sur l'appareil : maquette)
#   /suivi-de-mes-propositions  tableau de suivi (envois de l'appareil + lignes d'exemple de la maquette)
#   /moderation-agenda          back-office de modération, avec le contrôle du profil déclaré dans le fichier
#                               adhérents et une alerte s'il est erroné (commentaire d'Annabelle sur la maquette)
# Écrans non dessinés dans la maquette (étapes 1 Organisateur, 3 Dates, 4 Lieu, 6 Services) : propositions sobres,
# signalées comme telles sur la page des nouvelles pages.
import html
import chrome_da40 as K

B = K.B
esc = lambda s: html.escape(s or '', quote=True)

CATS = ['Dégustation', 'Portes ouvertes', 'Visite du domaine', 'Balade dans les vignes', 'Atelier', 'Repas au domaine', 'Pique-nique',
        'Soirée', 'Concert', 'Spectacle et exposition', 'Marché et salon', 'Vendanges']
OCC = ['Aucune', 'Saint-Martin (11 nov.)', 'Noël', 'Saint-Sylvestre']
LANG = ['Français', 'Anglais', 'Espagnol', 'Allemand', 'Autre']
STEPS = ['Organisateur', 'L’événement', 'Dates', 'Lieu', 'Accueil', 'Services', 'Visuels']
SERV = ['Vente de vin à emporter', 'Dégustation', 'Restauration sur place', 'Visite du chai', 'Parking', 'Toilettes', 'Espace enfants']

def _chips(name, items, typ='checkbox', checked=()):
    return '<div class="ch54" role="group">%s</div>' % ''.join(
        '<label><input type="%s" name="%s" value="%s"%s><span>%s</span></label>' % (typ, name, esc(v), ' checked' if v in checked else '', esc(v)) for v in items)

def _f(label, inp, help_='', right='', cls=''):
    return '<div class="fl54 %s"><div class="lb54"><label>%s</label>%s</div>%s%s</div>' % (
        cls, label, ('<span class="rt">%s</span>' % right) if right else '', inp, ('<p class="hp54">%s</p>' % help_) if help_ else '')

def _nav(prev=True, suiv='Suivant'):
    return ('<div class="nv54">%s<button type="button" class="lk54b" data-brouillon>Enregistrer le brouillon</button>'
            '<button type="button" class="btn red" data-next>%s →</button></div>') % (
        '<button type="button" class="btn line" data-prev>← Précédent</button>' if prev else '<span></span>', esc(suiv))

def _crumb(*items):
    return '<nav class="crumb" aria-label="Fil d’Ariane">%s</nav>' % '<span aria-hidden="true">/</span>'.join(
        ('<a href="%s">%s</a>' % (h, esc(l))) if h else '<span>%s</span>' % esc(l) for l, h in items)

BAND = '<div class="bd54" aria-hidden="true"><i></i><i></i><i></i><i></i></div>'

# ------------------------------------------------------------------ /proposer-un-evenement
def page_proposer():
    steps = ''.join('<li data-st="%d"><span class="n">%d</span>%s</li>' % (i, i, esc(t)) for i, t in enumerate(STEPS, 1))
    ecr = []
    # E · entrée par l'adresse e-mail
    ecr.append('''<section class="sc54" data-s="mail" aria-label="Votre adresse e-mail">
 <div class="g54 g54-3">
  <div class="cd54" id="m54-a"><p class="kk54">Avant tout</p><h2>Votre adresse e-mail</h2>
   %s
   <button type="button" class="btn red bl54" id="m54-go">Continuer</button>
   <p class="hp54">Pas de compte à créer. Si vous avez déjà publié, nous vous renvoyons votre lien d’accès privé.</p></div>
  <div class="cd54" id="m54-b" hidden><p class="kk54">Si l’adresse a déjà servi</p><p class="ok54">✓ Lien envoyé</p><h2>Vérifiez votre boîte mail</h2>
   <p>Vous avez déjà publié avec <b class="m54-v"></b>. Nous venons de vous envoyer votre lien d’accès privé&nbsp;: ouvrez-le pour retrouver et modifier vos publications.</p>
   <button type="button" class="btn line bl54" id="m54-re">Renvoyer le lien</button>
   <p><a href="%s/suivi-de-mes-propositions" class="lk54">Ouvrir le lien (maquette) →</a></p>
   <button type="button" class="lk54b" id="m54-autre">Ce n’est pas la bonne adresse&nbsp;?</button></div>
  <aside class="gr54"><h3>Et ensuite&nbsp;?</h3>
   <div class="li54"><b>Vous avez déjà publié</b><p>Un lien privé part dans votre boîte mail. Il ouvre «&nbsp;Suivi de mes propositions&nbsp;»&nbsp;; «&nbsp;Nouvelle publication&nbsp;» mène directement au formulaire.</p></div>
   <div class="li54"><b>C’est votre première fois</b><p>Vous passez aux conditions d’accès, puis au formulaire. À l’envoi, un e-mail vous demande de confirmer votre publication.</p></div></aside>
 </div>
</section>''' % (_f('Adresse e-mail *', '<input type="email" id="m54" name="mail" placeholder="contact@chateau-exemple.fr" autocomplete="email" required>', 'Celle que vous utiliserez pour toutes vos publications.'), B))
    # 00 · conditions d'accès
    ecr.append('''<section class="sc54" data-s="cond" aria-label="Conditions d’accès" hidden>
 <div class="g54">
  <div class="cd54"><p class="kk54">Avant de commencer</p><h2>Conditions d’accès</h2><p class="hp54">Les champs marqués * sont obligatoires.</p>
   <fieldset class="fl54"><legend>Je publie *</legend><div class="rd54">
    <label><input type="radio" name="type" value="evenement" checked><span><b>Un événement</b>Un rendez-vous à date précise ou sur plusieurs jours. Ex&nbsp;: Marché de Noël du 28 nov. au 3 déc.</span></label>
    <label><input type="radio" name="type" value="offre"><span><b>Une offre longue durée</b>Une prestation proposée annuelle, répétitive ou saisonnière. Ex&nbsp;: Visites et dégustations du domaine toute l’année.</span></label></div>
    <p class="hp54">Le public vient à une date précise&nbsp;? C’est un événement. Il choisit sa date dans une période&nbsp;? C’est une offre.</p></fieldset>
   <fieldset class="fl54"><legend>Je suis *</legend>%s</fieldset>
   <fieldset class="fl54"><div class="lb54"><legend>AOP produites *</legend><span class="rt">Au moins une</span></div>
    <div class="ck54">%s</div></fieldset>
   <div class="vg54" id="vg54"><p class="kk54">Vignerons uniquement</p>
    <label class="cb54"><input type="checkbox" name="cotis" value="1"><span><b>Je m’engage à être à jour de mes cotisations 2026 auprès de Planète Bordeaux. *</b><small>Une déclaration inexacte entraîne le refus de l’événement.</small></span></label>
    %s</div>
   <div class="nv54 nv54-c"><p class="hp54">Réponses mémorisées sur cet appareil pour 2026.</p><button type="button" class="btn red" id="c54-go" disabled>Commencer →</button></div>
  </div>
  <aside>
   <p class="kk54 mu">Ce qui est demandé</p>
   <table class="tb54"><thead><tr><th></th><th>Vigneron</th><th>Négoce</th></tr></thead><tbody>
    <tr><td>AOP produites</td><td>✓</td><td>✓</td></tr><tr><td>Engagement cotisation 2026</td><td>✓</td><td>–</td></tr><tr><td>N° d’identification déclarant</td><td>✓</td><td>–</td></tr></tbody></table>
   <div class="gr54"><h3>Bon à savoir</h3><ul><li>Accès libre&nbsp;: la page est visible de tous, rangée dans l’Espace adhérent.</li><li>Le négoce n’a pas de numéro cotisant&nbsp;: ses AOP suffisent.</li><li>Le bouton «&nbsp;Commencer&nbsp;» reste inactif tant qu’une condition manque.</li><li>Ces réponses ne sont jamais publiées.</li></ul></div>
  </aside>
 </div>
</section>''' % (_chips('qui', ['Vigneron', 'Négoce', 'Cave coopérative'], 'radio', ('Vigneron',)),
                 ''.join('<label class="cb54 cb54g"><input type="checkbox" name="aop" value="%s"><span><b>%s</b></span></label>' % (a, a) for a in ('Bordeaux', 'Bordeaux Supérieur', 'Crémant de Bordeaux')),
                 _f('Numéro d’identification déclarant *', '<input type="text" name="cvi" id="cvi54" inputmode="numeric" maxlength="10" placeholder="10 chiffres">', 'Sans ce numéro, impossible de continuer. Vérifié par l’équipe, jamais affiché au public.', '<span id="cvi54ok"></span>')))
    # étape 1 · organisateur (non dessinée : proposition)
    ecr.append('''<section class="sc54" data-s="1" hidden><div class="g54"><div class="cd54"><p class="kk54">Étape 1 sur 7</p><h2>Organisateur</h2><p class="hp54">Ces informations remplissent l’encadré «&nbsp;propriété&nbsp;» de votre fiche.</p>
 <div class="two54">%s%s</div><div class="two54">%s%s</div>%s<div class="two54">%s%s</div>%s%s</div>
 <aside class="gr54"><h3>Bon à savoir</h3><ul><li>Le téléphone n’est publié que si vous le choisissez pour la réservation (étape 5).</li><li>Vos réseaux apparaissent en liens sous le nom de la propriété.</li></ul></aside></div></section>''' % (
        _f('Nom de la propriété ou de la structure *', '<input name="orga" required>'), _f('Commune *', '<input name="orgaVille" required>'),
        _f('Prénom et nom du contact *', '<input name="contact" required autocomplete="name">'), _f('Téléphone *', '<input name="tel" type="tel" required autocomplete="tel">'),
        _f('E-mail', '<input name="mailAff" type="email" readonly>', 'Celui de votre accès. Pour en changer, revenez au début.'),
        _f('Site internet', '<input name="site" type="url" placeholder="https://">'), _f('Instagram', '<input name="insta" placeholder="@">'),
        _f('Facebook', '<input name="fb" type="url" placeholder="https://">'), _nav(False, 'Suivant : l’événement')))
    # étape 2 · l'événement (maquette)
    ecr.append('''<section class="sc54" data-s="2" hidden><div class="g54"><div class="cd54"><p class="kk54">Étape 2 sur 7</p><h2>L’événement</h2><p class="hp54">Les champs marqués * sont obligatoires.</p>
 <div class="lb54"><b>Date, heure et lieu *</b><span class="rt">Sert à l’archivage automatique</span></div>
 <div class="two54">%s%s</div><div class="two54">%s%s</div>
 <div class="ck54 row"><label class="cb54"><input type="checkbox" name="unjour" checked><span>Sur une seule journée</span></label><label class="cb54"><input type="checkbox" name="journee"><span>Toute la journée</span></label></div>
 <fieldset class="fl54"><legend>Lieu *</legend>%s</fieldset>
 <div class="two54">%s%s</div>%s
 <div class="map54" aria-hidden="true"><i></i><span id="sect54">Secteur détecté&nbsp;: —</span></div>
 <div class="ar54" id="ar54"><b>Archivage automatique</b><p>L’événement quitte l’agenda le lendemain de la date de fin. Sa page reste en ligne pour le référencement et pourra être republiée l’an prochain avec de nouvelles dates.</p></div>
 %s
 <fieldset class="fl54"><div class="lb54"><legend>Catégories *</legend><span class="rt"><span id="catn">0</span> / 3</span></div>%s<p class="hp54">3 maximum, la première que vous allez cocher est la catégorie principale&nbsp;: elle fixe l’étiquette et le visuel générique.</p></fieldset>
 <fieldset class="fl54"><div class="lb54"><legend>Occasion</legend><span class="rt">Facultatif</span></div>%s<p class="hp54">Fêtes proches de la date choisie. Affichée en étiquette rose et dans le filtre «&nbsp;Que faire pour…&nbsp;».</p></fieldset>
 %s%s
 <fieldset class="fl54"><legend>Langues parlées lors de l’événement</legend>%s</fieldset>
 %s</div>
 <aside><p class="kk54 mu">Aperçu de votre carte</p><div class="pc54" id="pc54"></div>
  <div class="gr54"><h3>Bon à savoir</h3><ul><li>Validation sous 3 jours ouvrés, par e-mail.</li><li>Proposez votre événement au moins 10 jours avant.</li><li>Pas de photo&nbsp;? Un visuel de la catégorie principale est appliqué.</li></ul></div></aside></div></section>''' % (
        _f('Date de début *', '<input type="date" name="d1" required>'), _f('Date de fin *', '<input type="date" name="d2" required>'),
        _f('Heure de début *', '<input type="time" name="h1" required>'), _f('Heure de fin *', '<input type="time" name="h2" required>'),
        _chips('lieuType', ['À la propriété (adresse pré-remplie)', 'Autre lieu'], 'radio', ('À la propriété (adresse pré-remplie)',)),
        _f('Nom du lieu *', '<input name="lieu" required>'), _f('Commune *', '<input name="ville" required>'),
        _f('Adresse *', '<input name="adr" required>', 'Suggestions d’adresse pendant la saisie. Déplacez l’épingle si besoin.'),
        _f('Titre de l’événement *', '<input name="titre" maxlength="70" required>', 'Court et concret&nbsp;: qui, quoi. Pas de majuscules continues ni d’emoji.', '<span data-cpt="titre">0</span> / 70'),
        _chips('cat', CATS), _chips('occ', OCC, 'radio', ('Aucune',)),
        _f('Accroche *', '<input name="accroche" maxlength="140" required>', 'Une phrase affichée sous le titre, sur la carte de l’agenda.', '<span data-cpt="accroche">0</span> / 140'),
        _f('Description *', '<textarea name="desc" rows="6" maxlength="500" required></textarea><div class="pg54"><i id="desc54"></i></div>', 'Entre 150 et 500 caractères, espaces et sauts de ligne non comptés.', '<span data-cpt="desc">0</span> / 500'),
        _chips('langue', LANG, 'checkbox', ('Français',)), _nav(True, 'Suivant : dates')))
    # étape 3 · dates (non dessinée)
    ecr.append('''<section class="sc54" data-s="3" hidden><div class="g54"><div class="cd54"><p class="kk54">Étape 3 sur 7</p><h2>Dates</h2><p class="hp54">La date principale est saisie à l’étape 2. Ajoutez ici les autres dates, ou la période d’une offre.</p>
 <div id="dts54"></div><button type="button" class="btn line" id="dt54add">+ Ajouter une date</button>
 <div class="of54" id="of54"><div class="two54">%s%s</div><fieldset class="fl54"><legend>Jours d’ouverture</legend>%s</fieldset></div>
 %s</div><aside class="gr54"><h3>Bon à savoir</h3><ul><li>Chaque date apparaît dans l’agenda et dans l’encart «&nbsp;En pratique&nbsp;».</li><li>Une offre longue durée reste en ligne toute sa période.</li></ul></aside></div></section>''' % (
        _f('Période du', '<input type="date" name="p1">'), _f('au', '<input type="date" name="p2">'), _chips('jours', ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']), _nav(True, 'Suivant : lieu')))
    # étape 4 · lieu (non dessinée)
    ecr.append('''<section class="sc54" data-s="4" hidden><div class="g54"><div class="cd54"><p class="kk54">Étape 4 sur 7</p><h2>Lieu et accès</h2><p class="hp54">L’adresse est saisie à l’étape 2. Aidez le public à trouver le lieu.</p>
 <fieldset class="fl54"><legend>Stationnement</legend>%s</fieldset>%s%s
 %s</div><aside class="gr54"><h3>Bon à savoir</h3><ul><li>Le bouton «&nbsp;Itinéraire&nbsp;» de la fiche utilise l’adresse de l’étape 2.</li></ul></aside></div></section>''' % (
        _chips('parking', ['Parking sur place', 'Dans la rue', 'Pas de stationnement'], 'radio'),
        _f('Point de rendez-vous', '<input name="rdv" maxlength="120" placeholder="Ex. : devant le chai">'),
        _f('Indications pour trouver le lieu', '<textarea name="indic" rows="3" maxlength="300"></textarea>'), _nav(True, 'Suivant : accueil')))
    # étape 5 · accueil et conditions (maquette)
    ecr.append('''<section class="sc54" data-s="5" hidden><div class="g54"><div class="cd54"><p class="kk54">Étape 5 sur 7</p><h2>Accueil et conditions d’entrée</h2><p class="hp54">Les champs marqués * sont obligatoires.</p>
 <fieldset class="fl54"><legend>Tarif *</legend>%s<p class="hp54">Si «&nbsp;Payant&nbsp;»&nbsp;: prix adulte, prix réduit et détail apparaissent.</p></fieldset>
 <div class="two54 three" id="px54" hidden>%s%s%s</div>
 <fieldset class="fl54"><legend>Réservation *</legend>%s</fieldset>
 <div class="rs54" id="rs54" hidden><p class="kk54">Affiché car la réservation est <span id="rsk"></span></p><div class="two54 three">%s%s%s</div></div>
 <div class="two54">%s%s</div>
 <label class="cb54"><input type="checkbox" name="placesLim"><span>Afficher «&nbsp;Places limitées à <span id="cap54">…</span>&nbsp;» sur la fiche publique</span></label>
 <fieldset class="fl54"><legend>Public *</legend>%s</fieldset>
 <div class="two54 pm54"><fieldset class="fl54"><legend>Accessibilité PMR *</legend>%s</fieldset><fieldset class="fl54"><legend>Animaux acceptés</legend>%s</fieldset></div>
 %s
 <fieldset class="fl54"><legend>Moyens de paiement acceptés</legend>%s</fieldset>
 %s</div><aside><p class="kk54 mu">Aperçu «&nbsp;En pratique&nbsp;»</p><div class="ep54" id="ep54"></div></aside></div></section>''' % (
        _chips('tarif', ['Gratuit', 'Payant', 'Participation libre'], 'radio', ('Gratuit',)),
        _f('Prix adulte', '<input name="prix" placeholder="15 €">'), _f('Prix réduit', '<input name="prixR" placeholder="10 €">'), _f('Détail', '<input name="prixD" placeholder="Assiette et verre compris">'),
        _chips('resa', ['Sans réservation', 'Conseillée', 'Obligatoire'], 'radio', ('Sans réservation',)),
        _f('Par téléphone', '<input name="resaTel" type="tel">'), _f('Via un lien', '<input name="resaLien" type="url" placeholder="https://">'), _f('Par mail', '<input name="resaMail" type="email">'),
        _f('Capacité d’accueil *', '<input name="cap" required placeholder="40 personnes">', 'Nombre maximum de visiteurs en même temps.'), _f('Taille des groupes', '<input name="groupes">'),
        _chips('public', ['Tout public', 'Adultes (+18 exclusivement)'], 'radio', ('Tout public',)),
        _chips('pmr', ['Accessible', 'Partiellement accessible', 'Non accessible'], 'radio'), _chips('animaux', ['Oui', 'Non'], 'radio'),
        _f('Précision <span class="opt">(facultatif)</span>', '<input name="pmrD" maxlength="120">', '', '<span data-cpt="pmrD">0</span> / 120'),
        _chips('paiement', ['CB', 'Espèces', 'Chèque', 'Chèques-vacances']), _nav(True, 'Suivant : services')))
    # étape 6 · services (non dessinée)
    ecr.append('''<section class="sc54" data-s="6" hidden><div class="g54"><div class="cd54"><p class="kk54">Étape 6 sur 7</p><h2>Services sur place</h2><p class="hp54">Ce que le public trouvera sur place. Affiché sur la fiche, sous «&nbsp;En pratique&nbsp;».</p>
 <fieldset class="fl54"><legend>Services</legend>%s</fieldset>%s
 %s</div><aside class="gr54"><h3>Bon à savoir</h3><ul><li>Loi Évin&nbsp;: on présente le vin et la dégustation, jamais la consommation.</li></ul></aside></div></section>''' % (
        _chips('serv', SERV), _f('Autre service', '<input name="servA" maxlength="80">'), _nav(True, 'Suivant : visuels')))
    # étape 7 · visuels, documents et envoi (maquette)
    ecr.append('''<section class="sc54" data-s="7" hidden><div class="g54"><div class="cd54"><p class="kk54">Étape 7 sur 7</p><h2>Visuels et documents</h2><p class="hp54">Les champs marqués * sont obligatoires.</p>
 <div class="lb54"><b>Photo principale</b><span class="rt">Recommandée</span></div>
 <div class="ph54" id="ph54"><img id="ph54i" alt="" hidden><div class="fr54"><span>Format 4:3 imposé · déplacez ou agrandissez le cadre</span></div><label class="up54" id="up54"><input type="file" accept="image/jpeg,image/png,image/webp" id="ph54f"><span>+ Importer une photo</span></label></div>
 <div class="bt54"><button type="button" class="btn red" id="ph54ok" disabled>Valider le cadrage</button><label class="btn line" for="ph54f">Remplacer</label><button type="button" class="lk54b" id="ph54x">Supprimer</button></div>
 <p class="hp54">Le cadrage s’ouvre dès l’import et ne peut pas être ignoré&nbsp;: toutes les photos de l’agenda ont le même format. JPG, PNG ou WebP · 2&nbsp;Mo max · 1600 × 1200&nbsp;px minimum une fois recadrée.</p>
 <p class="er54" id="ph54e" hidden></p>
 %s
 <label class="cb54"><input type="checkbox" name="droits"><span>Je détiens les droits de ces photos et autorise Planète Bordeaux à les utiliser pour promouvoir l’événement. *</span></label>
 <div class="lb54"><b>Galerie</b><span class="rt"><span id="gal54n">0</span> / 4</span></div>
 <div class="ga54" id="ga54"><label class="add54"><input type="file" accept="image/*" id="ga54f" multiple>+ Ajouter</label></div>
 <p class="hp54">Chaque photo de la galerie passe aussi par le cadrage 4:3.</p>
 <div class="lb54"><b>Pièces jointes (PDF)</b><span class="rt"><span id="pdf54n">0</span> / 2</span></div>
 <div id="pdf54"></div><label class="add54 wide"><input type="file" accept="application/pdf" id="pdf54f">+ Ajouter un PDF · programme, menu, tarifs, affiche · 5&nbsp;Mo max</label>
 <div class="gr54 av54"><h3>Avant d’envoyer</h3><p>Confirmation et lien de suivi envoyés à <b class="m54-v"></b>.</p>
  <label class="cb54"><input type="checkbox" name="ok1"><span>Je certifie l’exactitude des informations. *</span></label>
  <label class="cb54"><input type="checkbox" name="ok2"><span>J’ai lu et j’accepte la charte de publication de l’agenda. *</span></label>
  <label class="cb54"><input type="checkbox" name="ok3"><span>J’accepte le traitement de mes données pour la gestion de l’agenda. *</span></label></div>
 <div class="nv54"><button type="button" class="btn line" data-prev>← Précédent</button><button type="button" class="lk54b" id="ap54">Voir l’aperçu</button><button type="button" class="btn red" id="env54">Envoyer pour validation</button></div>
 <p class="er54" id="env54e" hidden></p>
 </div><aside><div class="gr54"><h3>Sans photo&nbsp;?</h3><p>Le visuel de la catégorie principale «&nbsp;<span class="cp54"></span>&nbsp;» est appliqué, choisi parmi 2 visuels à la charte.</p><div class="vg54g" id="vg54g"><span>Visuel générique · <span class="cp54"></span></span></div></div></aside></div></section>''' % (
        _f('Crédit photo', '<input name="credit" placeholder="Prénom Nom">', 'Affiché sur l’image.')))
    # aperçu de la fiche publique (07)
    ecr.append('<section class="sc54" data-s="apercu" hidden><div class="apb54"><button type="button" class="btn line" data-goto="7">← Revenir au formulaire</button><span>Aperçu avant envoi · la fiche telle qu’elle sera publiée</span></div><div id="fi54"></div></section>')
    # confirmation
    ecr.append('''<section class="sc54" data-s="ok" hidden><div class="cd54 ok54c"><p class="ok54">✓ Proposition envoyée</p><h2>Merci, c’est envoyé&nbsp;!</h2>
 <p>Votre proposition «&nbsp;<b id="ok54t"></b>&nbsp;» est entre les mains de l’équipe Planète Bordeaux. Validation sous 3 jours ouvrés&nbsp;: la réponse arrive à <b class="m54-v"></b>.</p>
 <div class="bt54"><a class="btn red" href="%s/suivi-de-mes-propositions">Suivi de mes propositions</a><button type="button" class="btn line" id="ok54n">Nouvelle publication</button></div>
 <p class="mq-note">Maquette&nbsp;: rien n’est envoyé, la proposition reste sur cet appareil.</p></div></section>''' % B)
    return '''<section class="ev54" id="ev54">
 <div class="wrap">
  %s
  <h1 class="t1 ev54-t" id="ev54T">Publier dans l’agenda</h1>
  <p class="lead ev54-l" id="ev54L">Page en accès libre, sans compte. Toutes les propositions sont relues par l’équipe Planète Bordeaux avant publication dans l’agenda.</p>
  %s
  <ol class="st54" id="st54" hidden>%s</ol>
  <form class="fo54" id="fo54" novalidate onsubmit="return false">%s</form>
 </div>
</section>
<script>%s</script>''' % (_crumb(('Espace adhérent', B + '/pro'), ('Publier dans l’agenda', '')), BAND, steps, '\n'.join(ecr), JS.replace('{{B}}', B))

# ------------------------------------------------------------------ /suivi-de-mes-propositions
EXEMPLES = [  # lignes d'exemple de la maquette Figma (Château Lacoste et autres noms fictifs)
    ('Pique-nique dans les vignes', 'Pique-nique · Balade dans les vignes', 'Sam. 6 juin 2027', 'corriger', 'var(--rose)',
     'Message de l’équipe · Photo non conforme · 22 nov.', 'La photo principale contient un texte incrusté. Merci d’en proposer une autre, ou de la retirer : le visuel générique de la catégorie sera appliqué.'),
    ('Les Lacoste à la Cave, à deux voix', 'Dégustation · Soirée', 'Jeu. 13 nov. 2026', 'attente', 'var(--claret)', '', ''),
    ('Atelier vins et fromages', 'Atelier', 'Jeu. 20 nov. 2026', 'publie', 'var(--rouge)', '', ''),
    ('Dégustations thématiques à la propriété', 'Offre œnotouristique · Dégustation', 'Toute l’année', 'publie-offre', 'var(--sup)', '', ''),
    ('Portes ouvertes de printemps', 'Portes ouvertes', '11 – 12 avr. 2027', 'brouillon', '#E8E6E1', '', ''),
    ('Soirée claret au chai', 'Soirée · Repas au domaine', 'Ven. 12 sept. 2026', 'refuse', 'var(--sup)', '', ''),
    ('Concert dans les vignes', 'Concert', 'Ven. 4 juil. 2026', 'passe', 'var(--jaune)', '', ''),
]

def page_suivi():
    return '''<section class="ev54 su54" id="su54">
 <div class="wrap">
  %s
  <div class="su54-h"><div><h1 class="t1 ev54-t">Suivi de mes propositions</h1>
  <p class="lead ev54-l">Ouvert après vérification de votre adresse e-mail. Retrouvez toutes les publications envoyées avec <b class="m54-v">votre adresse</b>.</p></div>
  <a class="btn red" href="%s/proposer-un-evenement#nouvelle">+ Nouvelle publication</a></div>
  %s
  <div class="al54" id="al54" hidden><div><b><span id="al54n">1</span> proposition à corriger</b><p>L’équipe Planète Bordeaux vous a laissé un message sur «&nbsp;<span id="al54t"></span>&nbsp;».</p></div><a class="btn red" href="#su54-l">Corriger</a></div>
  <div class="fi54" role="group" aria-label="Filtrer"><button type="button" data-f="" aria-pressed="true">Toutes (<span>0</span>)</button><button type="button" data-f="avenir">À venir (<span>0</span>)</button><button type="button" data-f="corriger">À corriger (<span>0</span>)</button><button type="button" data-f="brouillon">Brouillons (<span>0</span>)</button><button type="button" data-f="passe">Passées (<span>0</span>)</button></div>
  <div class="su54-t" id="su54-l" role="table" aria-label="Mes propositions"><div class="su54-r th54" role="row"><span role="columnheader">Événement</span><span role="columnheader">Date</span><span role="columnheader">Statut</span><span role="columnheader">Actions</span></div></div>
  <p class="hp54">Lien perdu&nbsp;? Revenez sur «&nbsp;Publier dans l’agenda&nbsp;» et saisissez votre adresse e-mail&nbsp;: un code vous est envoyé.</p>
  <p class="mq-note">Maquette&nbsp;: les lignes marquées «&nbsp;exemple&nbsp;» viennent de la maquette validée&nbsp;; vos envois de test s’ajoutent en haut.</p>
 </div>
</section>
<script>%s</script>''' % (_crumb(('Espace adhérent', B + '/pro'), ('Suivi de mes propositions', '')), B, BAND,
                           JS_SUIVI.replace('{{B}}', B).replace('{{EX}}', __import__('json').dumps(EXEMPLES, ensure_ascii=False)))

# ------------------------------------------------------------------ /moderation-agenda
MODO = [  # propositions d'exemple (noms fictifs de la maquette), avec le contrôle du fichier adhérents
    {'t': 'Les Lacoste à la Cave, à deux voix', 'o': 'Château Lacoste', 'q': 'vigneron', 'il': 'il y a 2 h', 'aop': 'AOP Bordeaux, Bordeaux Supérieur',
     'cvi': '3305600123', 'fic': 'ok', 'cot': 'engagement coché', 'cats': ['Dégustation', 'Soirée', 'Saint-Martin'], 'acc': 'Le père et la fille font goûter leur Bordeaux Supérieur et leur premier clairet.',
     'date': 'Jeudi 13 novembre 2026', 'h': '16 h – 18 h 30', 'lieu': 'La Cave des Bordeaux, Beychac-et-Caillau', 'prix': 'Gratuit', 'resa': 'Conseillée · 05 57 97 19 35'},
    {'t': 'Fête des vendanges', 'o': 'Vignobles Martin', 'q': 'vigneron', 'il': 'il y a 1 j', 'aop': 'AOP Bordeaux', 'cvi': '3305600456', 'fic': 'ok', 'cot': 'engagement coché',
     'cats': ['Vendanges', 'Repas au domaine'], 'acc': '—', 'date': '—', 'h': '—', 'lieu': '—', 'prix': '—', 'resa': '—'},
    {'t': 'Dégustation de Noël', 'o': 'Maison Durand', 'q': 'négoce', 'il': 'il y a 2 j', 'aop': 'AOP Bordeaux, Crémant de Bordeaux', 'cvi': '', 'fic': 'negoce', 'cot': 'non demandé (négoce)',
     'cats': ['Dégustation', 'Noël'], 'acc': '—', 'date': '—', 'h': '—', 'lieu': '—', 'prix': '—', 'resa': '—'},
    {'t': 'Atelier assemblage', 'o': 'Domaine de Bel Air', 'q': 'vigneron', 'il': 'il y a 3 j', 'relance': 1, 'aop': 'AOP Bordeaux Supérieur', 'cvi': '3305609999', 'fic': 'ko', 'cot': 'engagement coché',
     'cats': ['Atelier'], 'acc': '—', 'date': '—', 'h': '—', 'lieu': '—', 'prix': '—', 'resa': '—'},
]

def page_moderation():
    import json
    nav = ''.join('<li%s>%s</li>' % (c, l) for c, l in [('', 'Tableau de bord'), (' class="on0"', 'Événements'), (' class="sub on"', 'À valider · 4'), (' class="sub"', 'Publiés'), (' class="sub"', 'Archives'),
                                                         ('', 'Catégories et visuels'), ('', 'Occasions'), ('', 'Motifs de refus'), ('', 'Fichier adhérents'), ('', 'E-mails')])
    return '''<section class="ev54 mo54w">
 <div class="wrap">
  %s
  <h1 class="t1 ev54-t">Modération de l’agenda</h1>
  <p class="lead ev54-l">L’écran de l’équipe Planète Bordeaux pour relire les propositions. Le profil déclaré est vérifié dans le fichier adhérents&nbsp;: une alerte s’affiche s’il est erroné.</p>
  %s
  <div class="mo54" id="mo54">
   <nav class="mo54-n" aria-label="Back-office"><p class="lg">planète bordeaux</p><ul>%s</ul></nav>
   <div class="mo54-l"><h2>À valider</h2><p class="hp54">4 propositions · la plus ancienne il y a 3&nbsp;j</p><ul id="mo54l"></ul></div>
   <div class="mo54-p"><div class="lb54"><span class="kk54 mu">Aperçu tel que publié</span><button type="button" class="lk54b">Modifier directement</button></div><div class="mo54-c" id="mo54c"></div></div>
   <div class="mo54-r" id="mo54r"></div>
  </div>
  <p class="mq-note">Maquette&nbsp;: propositions et noms d’exemple (ceux de la maquette validée)&nbsp;; aucune action n’est envoyée.</p>
 </div>
</section>
<script>%s</script>''' % (_crumb(('Espace adhérent', B + '/pro'), ('Modération de l’agenda', '')), BAND, nav,
                           JS_MODO.replace('{{D}}', json.dumps(MODO, ensure_ascii=False)))

PAGES = {
    '/proposer-un-evenement': ('Publier dans l’agenda – Planète Bordeaux', 'Proposez votre événement ou votre offre œnotouristique dans l’agenda de Planète Bordeaux : sans compte, relu par l’équipe avant publication.', page_proposer, 'tpl-da tpl-ev54'),
    '/suivi-de-mes-propositions': ('Suivi de mes propositions – Planète Bordeaux', 'Retrouvez, corrigez et suivez les événements proposés à l’agenda de Planète Bordeaux.', page_suivi, 'tpl-da tpl-ev54'),
    '/moderation-agenda': ('Modération de l’agenda – Planète Bordeaux', 'Back-office de modération des propositions d’événements (maquette).', page_moderation, 'tpl-da tpl-ev54'),
}

# ------------------------------------------------------------------ scripts (maquette : tout reste dans le navigateur)
JS = r'''
(function(){
const B='{{B}}', f=document.getElementById('fo54'), $=s=>f.querySelector(s), $$=s=>[...f.querySelectorAll(s)];
const K={d:'pb54-ev-brouillon',m:'pb54-ev-mail',e:'pb54-ev-envois',c:'pb54-ev-cond'};
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}}, put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const MOIS=['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'], MOISL=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'], JOURS=['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'];
const COUL={'Dégustation':'var(--claret,#8E0E2D)','Soirée':'var(--sup)','Concert':'var(--rouge)','Atelier':'var(--rouge)','Vendanges':'var(--sup)','Pique-nique':'var(--rose)','Balade dans les vignes':'var(--rose)','Marché et salon':'var(--rouge)'};
const T=document.getElementById('ev54T'), L=document.getElementById('ev54L'), ST=document.getElementById('st54');
const TXT={mail:['Proposer un événement dans l’agenda','Événements et offres œnotouristiques des propriétés, soumis à validation des prérequis avant publication. Sans compte ni mot de passe : votre adresse e-mail suffit.'],
 cond:['Publier dans l’agenda','Page en accès libre, sans compte. Toutes les propositions sont relues par l’équipe Planète Bordeaux avant publication dans l’agenda.'],
 step:['Proposer un événement','Votre proposition est relue par l’équipe avant publication. Comptez 3 jours ouvrés. Votre brouillon est gardé sur cet appareil.'],
 '7':['Proposer un événement','Dernière étape. Une belle photo au bon format fait la différence dans l’agenda. Sans photo, le visuel de la catégorie principale est appliqué.'],
 '5':['Proposer un événement','Ces informations remplissent l’encart « En pratique » de votre fiche : combien, faut-il réserver, est-ce accessible.'],
 apercu:['Aperçu de votre fiche',''], ok:['Proposer un événement','']};
let cur='mail', photo=null, gal=[], pdfs=[];
function val(n){const els=$$('[name="'+n+'"]');if(!els.length)return'';if(els[0].type==='checkbox'&&els.length>1)return els.filter(e=>e.checked).map(e=>e.value);if(els[0].type==='radio'||els[0].type==='checkbox'&&els.length==1)return(els.find(e=>e.checked)||{}).value||'';return els[0].value.trim();}
let catOrder=[];
function data(){const o={};$$('input[name],textarea[name]').forEach(e=>{if(e.type==='file')return;const n=e.name;if(o[n]!==undefined)return;o[n]=val(n);});o.cat=catOrder.filter(c=>(o.cat||[]).includes(c));return o;}
function restore(o){if(!o)return;$$('input[name],textarea[name]').forEach(e=>{const v=o[e.name];if(v===undefined||e.type==='file')return;if(e.type==='checkbox'||e.type==='radio'){e.checked=Array.isArray(v)?v.includes(e.value):(e.type==='checkbox'&&!(['aop','cat','langue','paiement','serv','jours'].includes(e.name))?!!v:v===e.value);}else e.value=v;});catOrder=o.cat||[];}
function show(s){cur=s;if(s==='2'){const o=data();if(!o.lieu&&(o.lieuType||'').startsWith('À la propriété')){$('[name="lieu"]').value=o.orga||'';$('[name="ville"]').value=o.orgaVille||'';}}document.querySelectorAll('.sc54').forEach(x=>x.hidden=x.dataset.s!==s);const isStep=/^\d$/.test(s);ST.hidden=!isStep&&s!=='apercu';
 const t=TXT[s]||(isStep?TXT.step:TXT.cond);T.textContent=t[0];L.textContent=t[1];L.hidden=!t[1];
 if(isStep){ST.dataset.lab='Étape '+s+' sur 7 · '+ST.querySelector('li[data-st="'+s+'"]').textContent.replace(/^\d+/,'');}if(isStep)ST.querySelectorAll('li').forEach(li=>{const n=+li.dataset.st;li.className=n<+s?'done':n==+s?'on':'';});
 if(s==='apercu')ST.hidden=true;refresh();if(!show.init){show.init=1;return;}window.scrollTo({top:document.getElementById('ev54').offsetTop-80,behavior:'smooth'});}
// e-mail
const mail=document.getElementById('m54');mail.value=get(K.m,'')||'';
function setMail(v){put(K.m,v);document.querySelectorAll('.m54-v').forEach(b=>b.textContent=v);const a=$('[name="mailAff"]');if(a)a.value=v;}
document.getElementById('m54-go').onclick=()=>{const v=mail.value.trim();if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)){mail.focus();mail.setCustomValidity('Adresse e-mail invalide');mail.reportValidity();return;}mail.setCustomValidity('');setMail(v);
 const deja=get(K.e,[]).some(x=>x.mail===v);if(deja){document.getElementById('m54-a').hidden=true;document.getElementById('m54-b').hidden=false;}else show(get(K.c,null)?'1':'cond');};
document.getElementById('m54-re').onclick=e=>{e.target.textContent='Lien renvoyé ✓';};
document.getElementById('m54-autre').onclick=()=>{document.getElementById('m54-a').hidden=false;document.getElementById('m54-b').hidden=true;mail.focus();};
// conditions
const cvi=document.getElementById('cvi54'), go=document.getElementById('c54-go'), vg=document.getElementById('vg54');
function cond(){const qui=val('qui'), aop=val('aop')||[], neg=qui==='Négoce';vg.hidden=neg;const okCvi=/^\d{10}$/.test(cvi.value.trim());
 document.getElementById('cvi54ok').innerHTML=cvi.value?(okCvi?'<span class="okv">✓ Format valide</span>':'<span class="kov">10 chiffres attendus</span>'):'';
 go.disabled=!(aop.length&&(neg||(val('cotis')&&okCvi)));}
f.addEventListener('change',cond);cvi.addEventListener('input',cond);
go.onclick=()=>{put(K.c,{qui:val('qui'),aop:val('aop'),type:val('type')});show('1');};
// navigation
f.addEventListener('click',e=>{const b=e.target.closest('[data-next],[data-prev],[data-goto],[data-brouillon]');if(!b)return;
 if(b.hasAttribute('data-brouillon')){put(K.d,data());b.textContent='Brouillon enregistré ✓';setTimeout(()=>b.textContent='Enregistrer le brouillon',1800);return;}
 if(b.dataset.goto){show(b.dataset.goto);return;}
 const n=+cur;if(b.hasAttribute('data-prev')){show(String(Math.max(1,n-1)));return;}
 const sc=f.querySelector('.sc54[data-s="'+n+'"]'), req=[...sc.querySelectorAll('[required]')].filter(x=>!x.value.trim());
 let msg='';if(n===2){const d=data();if(!d.cat.length)msg='Choisissez au moins une catégorie.';const l=(d.desc||'').replace(/\s/g,'').length;if(l&&l<150)msg='La description doit faire au moins 150 caractères.';}
 if(req.length){req[0].focus();req[0].reportValidity&&req[0].setCustomValidity('Champ obligatoire');req[0].reportValidity();req[0].setCustomValidity('');return;}
 if(msg){alert(msg);return;}put(K.d,data());show(String(n+1));});
// compteurs, catégories (3 max, la première est la principale)
f.addEventListener('input',e=>{const c=f.querySelector('[data-cpt="'+e.target.name+'"]');if(c)c.textContent=e.target.name==='desc'?e.target.value.replace(/\s/g,'').length:e.target.value.length;refresh();});
f.addEventListener('change',e=>{const x=e.target;if(x.name==='cat'){if(x.checked){if(catOrder.length>=3){x.checked=false;return;}catOrder.push(x.value);}else catOrder=catOrder.filter(c=>c!==x.value);}
 if(x.name==='lieuType'){const p=x.value.startsWith('À la propriété');if(p){const o=data();$('[name="lieu"]').value=o.orga||'';$('[name="ville"]').value=o.orgaVille||'';}}refresh();});
// dates supplémentaires
document.getElementById('dt54add').onclick=()=>{const d=document.createElement('div');d.className='two54 dt54';d.innerHTML='<div class="fl54"><div class="lb54"><label>Date</label></div><input type="date" name="dx"></div><div class="fl54"><div class="lb54"><label>Horaires</label></div><input name="dxh" placeholder="10 h – 18 h"></div>';document.getElementById('dts54').append(d);};
// visuels
const pf=document.getElementById('ph54f'), pi=document.getElementById('ph54i'), pe=document.getElementById('ph54e'), pok=document.getElementById('ph54ok');
pf.onchange=()=>{const fi=pf.files[0];if(!fi)return;const r=new FileReader();r.onload=()=>{const im=new Image();im.onload=()=>{const w=Math.min(im.naturalWidth,im.naturalHeight*4/3);pe.hidden=!(w<1600||fi.size>2e6);
  pe.textContent=fi.size>2e6?'« '+fi.name+' » dépasse 2 Mo.':'« '+fi.name+' » ne fait que '+Math.round(w)+' px de large : une fois recadrée en 4:3, elle serait floue. Minimum 1600 × 1200 px après recadrage.';
  pi.src=r.result;pi.hidden=false;document.getElementById('ph54').classList.add('has');pok.disabled=false;photo=r.result;refresh();};im.src=r.result;};r.readAsDataURL(fi);};
pok.onclick=()=>{pok.textContent='Cadrage validé ✓';pok.disabled=true;};
document.getElementById('ph54x').onclick=()=>{photo=null;pi.hidden=true;pi.removeAttribute('src');pf.value='';pe.hidden=true;document.getElementById('ph54').classList.remove('has');pok.disabled=true;pok.textContent='Valider le cadrage';refresh();};
const gf=document.getElementById('ga54f');gf.onchange=()=>{[...gf.files].slice(0,4-gal.length).forEach(fi=>{const r=new FileReader();r.onload=()=>{gal.push(r.result);drawGal();};r.readAsDataURL(fi);});gf.value='';};
function drawGal(){const g=document.getElementById('ga54');g.querySelectorAll('.gi54').forEach(x=>x.remove());gal.forEach((s,i)=>{const d=document.createElement('div');d.className='gi54';d.innerHTML='<img alt=""><button type="button" aria-label="Retirer">×</button>';d.querySelector('img').src=s;d.querySelector('button').onclick=()=>{gal.splice(i,1);drawGal();};g.insertBefore(d,g.lastElementChild);});document.getElementById('gal54n').textContent=gal.length;g.lastElementChild.hidden=gal.length>=4;}
const df=document.getElementById('pdf54f');df.onchange=()=>{const fi=df.files[0];df.value='';if(!fi||pdfs.length>=2)return;pdfs.push({n:fi.name,s:(fi.size/1e6).toFixed(1).replace('.',',')+' Mo',t:'Programme'});drawPdf();};
function drawPdf(){const p=document.getElementById('pdf54');p.innerHTML='';pdfs.forEach((x,i)=>{const d=document.createElement('div');d.className='pd54';d.innerHTML='<span class="tg">PDF</span><span><b></b><small></small></span><select aria-label="Type de document"><option>Programme</option><option>Menu</option><option>Tarifs</option><option>Affiche</option></select><button type="button" class="lk54b">Retirer</button>';d.querySelector('b').textContent=x.n;d.querySelector('small').textContent=x.s;const se=d.querySelector('select');se.value=x.t;se.onchange=()=>x.t=se.value;d.querySelector('button').onclick=()=>{pdfs.splice(i,1);drawPdf();};p.append(d);});document.getElementById('pdf54n').textContent=pdfs.length;df.parentElement.hidden=pdfs.length>=2;}
// aperçus
const esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function dt(s){if(!s)return null;const d=new Date(s+'T12:00');return isNaN(d)?null:d;}
function hh(s){return s?s.replace(':00',' h').replace(':',' h '):'';}
function quand(o){const a=dt(o.d1),b=dt(o.d2);if(!a)return'';let t=JOURS[a.getDay()]+' '+a.getDate()+' '+MOISL[a.getMonth()]+' '+a.getFullYear();if(b&&b>a)t='Du '+a.getDate()+' '+MOISL[a.getMonth()]+' au '+b.getDate()+' '+MOISL[b.getMonth()]+' '+b.getFullYear();return t[0].toUpperCase()+t.slice(1);}
function chips(o){const c=[];c.push((o.lieuType||'').startsWith('À la propriété')?['Découverte à la propriété','pp']:['Événement','ev']);(o.cat||[]).slice(0,2).forEach((x,i)=>c.push([x,i?'ol':'rg']));if(o.occ&&o.occ!=='Aucune')c.push([o.occ.replace(/ \(.*/,''),'oc']);return c.map(([t,k])=>'<span class="cg54 '+k+'">'+esc(t)+'</span>').join('');}
function visuel(o,big){const c=(o.cat||[])[0]||'Dégustation';return photo?'<img src="'+photo+'" alt="">':'<span class="gv54" style="--c:'+(COUL[c]||'var(--sup)')+'">Visuel générique « '+esc(c)+' »</span>';}
function pratique(o){const row=(k,v,s)=>v?'<div><dt>'+k+'</dt><dd>'+esc(v)+(s?'<small>'+esc(s)+'</small>':'')+'</dd></div>':'';
 const prix=o.tarif==='Payant'?(o.prix||'Payant')+(o.prixR?' · réduit '+o.prixR:''):o.tarif;const resa=o.resa==='Sans réservation'?'Sans réservation':o.resa;
 return '<h3>En pratique</h3><dl>'+row('Date',quand(o))+row('Heures',o.journee?'Toute la journée':(hh(o.h1)&&hh(o.h1)+' – '+hh(o.h2)))+row('Lieu',o.lieu,[o.adr,o.ville].filter(Boolean).join(', '))+row('Prix',prix,o.tarif==='Payant'?o.prixD:'')+row('Réservation',resa,o.resa!=='Sans réservation'?(o.resaTel||'')+(o.placesLim&&o.cap?' · Places limitées à '+o.cap.replace(/\D+/g,''):''):'')+row('Accessibilité',o.pmr?(o.pmr==='Accessible'?'Accessible PMR':o.pmr):'',o.pmrD)+row('Public',o.public==='Adultes (+18 exclusivement)'?'Adultes (+18)':o.public)+'</dl>'
 +(o.resaLien?'<a class="btn red">Réserver en ligne</a>':'')+'<a class="btn line">Itinéraire</a>'+(o.resaTel?'<a class="btn line">'+esc(o.resaTel)+'</a>':'')+'<a class="btn line">Ajouter à mon agenda</a>';}
function refresh(){const o=data();document.querySelectorAll('.cp54').forEach(x=>x.textContent=(o.cat||[])[0]||'Dégustation');const g=document.getElementById('vg54g');if(g)g.style.setProperty('--c',COUL[(o.cat||[])[0]]||'var(--sup)');
 const a=dt(o.d1);const pc=document.getElementById('pc54');if(pc)pc.innerHTML='<div class="pv">'+visuel(o)+(a?'<span class="dd"><b>'+a.getDate()+'</b>'+MOIS[a.getMonth()]+'</span>':'')+'</div><div class="cgs">'+chips(o)+'</div><h3>'+esc(o.titre||'Titre de l’événement')+'</h3><p>'+esc(o.accroche||'Votre accroche s’affiche ici.')+'</p><p class="vi">'+esc((o.ville||'').toUpperCase())+'</p>';
 const ep=document.getElementById('ep54');if(ep)ep.innerHTML=pratique(o);
 const px=document.getElementById('px54');if(px)px.hidden=o.tarif!=='Payant';const rs=document.getElementById('rs54');if(rs){rs.hidden=o.resa==='Sans réservation'||!o.resa;document.getElementById('rsk').textContent=(o.resa||'').toLowerCase();}
 const cp=document.getElementById('cap54');if(cp)cp.textContent=(o.cap||'…').replace(/\D+/g,'')||'…';document.getElementById('catn').textContent=(o.cat||[]).length;
 const b=dt(o.d2)||a;const ar=document.getElementById('ar54');if(ar&&b){const n=new Date(b);n.setDate(n.getDate()+1);ar.querySelector('b').textContent='Archivage automatique le '+n.toLocaleDateString('fr-FR');}
 const se=document.getElementById('sect54');if(se)se.textContent=o.ville?'Commune : '+o.ville:'Secteur détecté : —';
 const of=document.getElementById('of54');if(of)of.hidden=(get(K.c,{}).type||val('type'))!=='offre';
 const dl=(o.desc||'').replace(/\s/g,'').length, pg=document.getElementById('desc54');if(pg){pg.style.width=Math.min(100,dl/5)+'%';pg.className=dl>=150?'ok':'';}
 if(cur==='apercu')document.getElementById('fi54').innerHTML=fiche(o);}
function fiche(o){const p=(o.desc||'').split(/\n+/).filter(Boolean).map(x=>'<p>'+esc(x)+'</p>').join('');const sv=[...(o.serv||[]),o.servA].filter(Boolean);
 return '<div class="fic54"><nav class="crumb"><a>Accueil</a><span>/</span><a>Agenda</a><span>/</span><span>'+esc((o.cat||[])[0]||'')+'</span></nav><div class="cgs">'+chips(o)+'<span class="pub">Aperçu avant publication</span></div><h1 class="t1">'+esc(o.titre)+'</h1><p class="lead">'+esc(o.accroche)+'</p>'
 +'<div class="bn54">'+visuel(o)+(o.credit?'<span class="cr">Photo '+esc(o.credit)+'</span>':'')+'</div><div class="fg54"><div class="prose">'+p+(gal.length?'<div class="gl54">'+gal.map(s=>'<img src="'+s+'" alt="">').join('')+'</div>':'')+(pdfs.length?'<p class="kk54 mu">À télécharger</p>'+pdfs.map(x=>'<div class="pd54"><span class="tg">PDF</span><span><b>'+esc(x.t)+'</b></span><small>'+esc(x.s)+'</small></div>').join(''):'')+'</div>'
 +'<aside><div class="ep54">'+pratique(o)+(sv.length?'<p class="kk54 mu">Sur place</p><p>'+sv.map(esc).join(' · ')+'</p>':'')+'</div><div class="pr54"><span class="pv"></span><div><b>'+esc(o.orga)+'</b><small>'+esc([o.orgaVille,(get(K.c,{}).aop||[]).join(', ')].filter(Boolean).join(' · '))+'</small><p>'+[o.site&&'Site',o.insta&&'Instagram',o.fb&&'Facebook'].filter(Boolean).join(' · ')+'</p></div></div>'
 +'<p class="kk54 mu">Partager</p><div class="sh54"><span>Copier le lien</span><span>E-mail</span><span>Facebook</span><span>WhatsApp</span></div></aside></div></div>';}
document.getElementById('ap54').onclick=()=>show('apercu');
document.getElementById('env54').onclick=()=>{const o=data(), e=document.getElementById('env54e');if(!(o.ok1&&o.ok2&&o.ok3&&(!photo||o.droits))){e.hidden=false;e.textContent=!(o.ok1&&o.ok2&&o.ok3)?'Cochez les trois cases « Avant d’envoyer ».':'Confirmez que vous détenez les droits de la photo.';return;}
 e.hidden=true;const l=get(K.e,[]);l.unshift({mail:get(K.m,''),titre:o.titre,cats:o.cat,d1:o.d1,statut:'attente',le:Date.now()});put(K.e,l);localStorage.removeItem(K.d);document.getElementById('ok54t').textContent=o.titre;show('ok');};
document.getElementById('ok54n').onclick=()=>{f.reset();catOrder=[];photo=null;gal=[];pdfs=[];drawGal();drawPdf();setMail(get(K.m,''));show('1');};
// reprise
restore(get(K.d,null));if(get(K.m,'')){setMail(get(K.m,''));}cond();refresh();
show('mail');if(location.hash==='#nouvelle'&&get(K.m,''))show(get(K.c,null)?'1':'cond');
})();
'''

JS_SUIVI = r'''
(function(){
const B='{{B}}', EX={{EX}};
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}};
const m=get('pb54-ev-mail','');if(m)document.querySelectorAll('.m54-v').forEach(b=>b.textContent=m);
const esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MOIS=['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'];
const ST={corriger:['À corriger','co',['Corriger']],attente:['En attente','at',['Modifier','Dupliquer']],publie:['Publié','pu',['Voir','Modifier','Complet','Annuler']],'publie-offre':['Publié','pu',['Voir','Modifier','Reconfirmer']],
 brouillon:['Brouillon','br',['Reprendre','Supprimer']],refuse:['Refusé','re',['Voir le motif']],passe:['Passé','pa',['Actualiser pour 2027']]};
const FIL={corriger:'corriger',attente:'avenir',publie:'avenir','publie-offre':'avenir',brouillon:'brouillon',passe:'passe',refuse:''};
const rows=[];
get('pb54-ev-envois',[]).filter(x=>!m||x.mail===m).forEach(x=>{let d='';if(x.d1){const a=new Date(x.d1+'T12:00');d=a.getDate()+' '+MOIS[a.getMonth()]+' '+a.getFullYear();}rows.push({t:x.titre,c:(x.cats||[]).join(' · '),d,s:'attente',col:'var(--claret)',moi:1});});
const br=get('pb54-ev-brouillon',null);if(br&&br.titre)rows.push({t:br.titre,c:(br.cat||[]).join(' · '),d:'',s:'brouillon',col:'#E8E6E1',moi:1});
EX.forEach(([t,c,d,s,col,mt,mx])=>rows.push({t,c,d,s,col,mt,mx}));
const L=document.getElementById('su54-l');
function draw(fl){L.querySelectorAll('.su54-r:not(.th54)').forEach(x=>x.remove());rows.filter(r=>!fl||FIL[r.s]===fl).forEach(r=>{const [lab,k,acts]=ST[r.s];const d=document.createElement('div');d.className='su54-r';d.setAttribute('role','row');
 d.innerHTML='<span class="ev"><i style="background:'+r.col+'"></i><span><b>'+esc(r.t)+'</b><small>'+esc(r.c)+(r.moi?'':' · exemple')+'</small></span></span><span>'+esc(r.d)+'</span><span><em class="sb54 '+k+'">'+lab+'</em></span><span class="ac">'+acts.map((a,i)=>'<a href="'+(a==='Corriger'||a==='Reprendre'||a==='Modifier'?B+'/proposer-un-evenement#nouvelle':'#')+'"'+(['Annuler','Supprimer'].includes(a)?' class="mu"':'')+'>'+a+'</a>').join('')+'</span>'+(r.mt?'<div class="ms54"><b>'+esc(r.mt)+'</b><p>'+esc(r.mx)+'</p></div>':'');L.append(d);});}
const btn=[...document.querySelectorAll('.fi54 button')];btn.forEach(b=>{b.querySelector('span').textContent=rows.filter(r=>!b.dataset.f||FIL[r.s]===b.dataset.f).length;b.onclick=()=>{btn.forEach(x=>x.setAttribute('aria-pressed',x===b));draw(b.dataset.f);};});
const cor=rows.filter(r=>r.s==='corriger');if(cor.length){document.getElementById('al54').hidden=false;document.getElementById('al54n').textContent=cor.length;document.getElementById('al54t').textContent=cor[0].t;}
draw('');
})();
'''

JS_MODO = r'''
(function(){
const D={{D}}, esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const L=document.getElementById('mo54l'), C=document.getElementById('mo54c'), R=document.getElementById('mo54r');
function sel(i){const x=D[i];L.querySelectorAll('li').forEach((li,k)=>li.classList.toggle('on',k===i));
 C.innerHTML='<span class="cg54 pp">À la propriété</span><span class="gv54" style="--c:var(--claret,#8E0E2D)">Photo de l’événement</span><div class="cgs">'+x.cats.map((c,k)=>'<span class="cg54 '+(k===x.cats.length-1&&['Saint-Martin','Noël'].includes(c)?'oc':'ol')+'">'+esc(c)+'</span>').join('')+'</div><h3>'+esc(x.t)+'</h3><p>'+esc(x.acc)+'</p><dl>'
  +[['Date',x.date],['Heures',x.h],['Lieu',x.lieu],['Prix',x.prix],['Réservation',x.resa]].map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+esc(v)+'</dd></div>').join('')+'</dl><a class="lk54">Voir la fiche complète →</a>';
 const fic=x.fic==='ok'?'<p class="fk ok">✓ N° déclarant '+x.cvi+' · trouvé dans le fichier adhérents</p>':x.fic==='negoce'?'<p class="fk">Négoce · pas de numéro cotisant demandé, AOP déclarées</p>':
  '<div class="fk ko" role="alert"><b>⚠ Profil à vérifier</b><p>N° déclarant '+x.cvi+' introuvable dans le fichier adhérents. Vérifiez le numéro avant de publier&nbsp;; sinon, motif «&nbsp;Adhésion non à jour&nbsp;».</p></div>';
 R.innerHTML='<div class="pf54"><b>Profil déclaré</b><p>'+esc(x.q[0].toUpperCase()+x.q.slice(1))+' · '+esc(x.aop)+'</p>'+(x.cvi?'<p>N° déclarant '+x.cvi+'</p>':'')+'<p>Cotisation 2026&nbsp;: '+esc(x.cot)+'</p>'+fic+'</div>'
  +'<div class="ct54"><b>Contrôles automatiques</b><p>✓ Champs obligatoires complets</p><p>✓ Description 303 / 500</p><p>✓ Photo 2400 × 1800 px, crédit renseigné</p><p>✓ Aucun doublon détecté</p></div>'
  +'<p class="kk54 mu">Charte de publication</p>'+['Bordelais ou AOP du Syndicat','Texte conforme à la loi Évin','Pas de contenu purement commercial','Photo nette, sans texte incrusté','Infos pratiques cohérentes'].map((c,k)=>'<label class="cb54"><input type="checkbox"'+(k<4&&x.fic!=='ko'?' checked':'')+'><span>'+c+'</span></label>').join('')
  +'<p class="kk54 mu">Mise en avant</p>'+['À la une (bloc accueil)','Immanquable','À relayer : Lettre d’info, réseaux'].map((c,k)=>'<label class="cb54"><input type="checkbox"'+(k===2?' checked':'')+'><span>'+c+'</span></label>').join('')
  +'<label class="fl54"><span class="lb54"><b>Motif (modification ou refus)</b></span><select><option>Choisir un motif</option><option'+(x.fic==='ko'?' selected':'')+'>Adhésion non à jour</option><option>Photo non conforme</option><option>Texte non conforme à la loi Évin</option><option>Informations incomplètes</option><option>Hors AOP du Syndicat</option><option>Doublon</option></select><small class="hp54">Dont «&nbsp;Adhésion non à jour&nbsp;». Envoyé au déposant par e-mail.</small></label>'
  +'<button type="button" class="btn red bl54"'+(x.fic==='ko'?' disabled title="Profil à vérifier"':'')+'>Approuver et publier</button><button type="button" class="btn line bl54">Demander une modification</button><button type="button" class="lk54b bl54">Refuser</button>'
  +'<p class="kk54 mu">Historique</p><p class="hp54">Envoyé par le déposant · '+esc(x.il)+'</p>';
 R.querySelectorAll('.bl54').forEach(b=>b.onclick=()=>{b.textContent=b.textContent.replace(/ ✓.*/,'')+' ✓ (maquette)';});}
D.forEach((x,i)=>{const li=document.createElement('li');li.innerHTML='<button type="button"><b>'+esc(x.t)+'</b><small>'+esc(x.o)+' · '+esc(x.q)+' · '+esc(x.il)+(x.relance?' <em>Relance</em>':'')+(x.fic==='ko'?' <em class="ko">Profil ?</em>':'')+'</small></button>';li.querySelector('button').onclick=()=>sel(i);L.append(li);});
sel(0);
})();
'''
