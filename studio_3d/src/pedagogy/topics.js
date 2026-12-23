// Une notion = un écran dans la section « Comprendre ».
export const TOPICS = [
  {
    mode: 'overview',
    kicker: 'Vue d’ensemble',
    title: 'Les 4 objectifs du projet',
    desc: 'Couvrir tout le bâtiment, identifier chaque utilisateur, isoler les invités et garder la connexion en se déplaçant.',
  },
  {
    mode: 'coverage',
    kicker: 'Couverture radio',
    title: '99,91 % du bâtiment au-dessus de -67 dBm',
    desc: 'Trois bornes Wi-Fi 6 au plafond suffisent pour couvrir 2 100 m², avec un rapport signal/bruit moyen de 42 dB.',
  },
  {
    mode: 'spectrum',
    kicker: 'Plan de fréquences',
    title: 'Des canaux qui ne se chevauchent pas',
    desc: 'En 2,4 GHz : 1, 6 et 11. En 5 GHz : 36, 52 et 100. Essaie un mauvais plan pour voir les collisions.',
    controls: 'channels',
  },
  {
    mode: 'ecosystem',
    kicker: 'Intégration',
    title: 'Le Groupe 08 relié aux autres groupes',
    desc: 'Switch du G01, RADIUS du G07, adresses IP du G03 et cours Moodle du G09 : notre Wi-Fi s’appuie sur eux.',
  },
  {
    mode: 'radius',
    kicker: 'Authentification 802.1X',
    title: 'Un seul Wi-Fi, un VLAN par profil',
    desc: 'FreeRADIUS reconnaît l’utilisateur et le place dans le bon VLAN. Change de profil ou coupe RADIUS-01.',
    controls: 'radius',
  },
  {
    mode: 'vlan100',
    kicker: 'Réseau invités',
    title: 'Internet oui, campus non',
    desc: 'Trois protections empêchent un visiteur d’atteindre Moodle ou l’administration. Désactive-en une pour voir la faille.',
    controls: 'guest',
  },
  {
    mode: 'roaming',
    kicker: 'Mobilité',
    title: 'Changer de borne en 21,4 ms',
    desc: 'Une personne traverse le bâtiment : avec 802.11k/v/r, le passage d’une borne à l’autre est invisible.',
    controls: 'roaming',
  },
  {
    mode: 'luci',
    kicker: 'Configuration réelle',
    title: 'Ce qui tourne dans OpenWrt',
    desc: 'Les réglages appliqués sur les bornes : sécurité, serveurs RADIUS, VLAN dynamiques et itinérance.',
  },
  {
    mode: 'validation',
    kicker: 'Validation',
    title: '12 tests sur 12 réussis',
    desc: 'Chaque réglage est vérifié automatiquement, et nous séparons clairement ce qui est réel de ce qui est simulé.',
  },
];
