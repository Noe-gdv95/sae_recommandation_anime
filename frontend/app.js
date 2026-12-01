


const API_URL = "http://localhost:8000";
const METHODES = [
    { id: "contenu", libelle: "Par genres" },
    { id: "collaboratif", libelle: "Par spectateurs" },
];
const TYPES = { TV: "Série TV", Movie: "Film", OVA: "OVA", ONA: "ONA", Special: "Spécial", Music: "Clip" };

const TEINTES = {
    Action: 8, Adventure: 28, Comedy: 45, Drama: 280, Romance: 335, "Sci-Fi": 195, Fantasy: 260,
    Horror: 350, Mystery: 235, "Slice of Life": 150, Sports: 20, Supernatural: 290,
    Psychological: 310, Mecha: 210, Magic: 270, School: 170,
};

const $ = (id) => document.getElementById(id);
let animeOuvert = null;
let methodeChoisie = METHODES[0].id;
let graphique = null;
let minuteur = null;


async function api(chemin, parametres = {}) {
    const url = new URL(chemin, API_URL);
    Object.entries(parametres).forEach(([cle, valeur]) => valeur && url.searchParams.set(cle, valeur));
    const reponse = await fetch(url);
    if (!reponse.ok) throw Object.assign(new Error(`Erreur ${reponse.status}`), { status: reponse.status });
    return reponse.json();
}

function creer(balise, classe, texte) {
    const noeud = document.createElement(balise);
    if (classe) noeud.className = classe;
    if (texte !== undefined) noeud.textContent = texte;
    return noeud;
}

const nombre = (n) => (n == null ? "?" : Number(n).toLocaleString("fr-FR"));
const note = (n) => (n == null ? "?" : Number(n).toFixed(2).replace(".", ","));
const duree = (ms) => `${Number(ms).toLocaleString("fr-FR", { maximumFractionDigits: 2 })} ms`;
const episodes = (n) => (n == null ? "Inconnu" : nombre(n));

function message(id, texte = "", erreur = false) {
    $(id).textContent = texte;
    $(id).classList.toggle("message--erreur", erreur);
}

function teinte(genre) {
    return TEINTES[genre] ?? [...genre].reduce((somme, c) => somme + c.charCodeAt(0) * 7, 0) % 360;
}

function colorier(noeud, genres) {
    const premiere = genres.length ? teinte(genres[0]) : 250;
    const seconde = genres.length > 1 ? teinte(genres[1]) : (premiere + 50) % 360;
    noeud.style.setProperty("--t1", premiere);
    noeud.style.setProperty("--t2", seconde);
}

function etiquettes(liste, genres, max = genres.length) {
    liste.replaceChildren(...genres.slice(0, max).map((genre) => creer("li", "etiquette", genre)));
}

/*  Catalogue  */
async function chargerStats() {
    try {
        const stats = await api("/api/stats");
        $("stats").textContent = `${nombre(stats.animes_count)} animes dans ${nombre(stats.genres_count)} genres`;
    } catch {
        $("stats").textContent = "";
    }
}

async function chargerGenres() {
    try {
        const genres = await api("/api/genres");
        $("filtre-genre").append(...genres.map((genre) => new Option(genre.nom, genre.id)));
        $("champ-genre").hidden = false;
    } catch {
        console.info("Route /api/genres absente : filtre par genre masqué.");
    }
}

async function chargerCatalogue() {
    message("message", "Chargement…");
    try {
        const animes = await api("/api/animes", {
            q: $("recherche").value.trim(),
            genre_id: $("filtre-genre").value,
            type_anime: $("filtre-type").value,
            limit: 24,
        });
        $("grille").replaceChildren(...animes.map(creerCarte));
        $("compteur").textContent = animes.length ? `${animes.length} résultat${animes.length > 1 ? "s" : ""}, du plus populaire au moins populaire` : "";
        message("message", animes.length ? "" : "Aucun anime ne correspond à ta recherche.");
    } catch {
        $("grille").replaceChildren();
        $("compteur").textContent = "";
        message("message", "Impossible de joindre l'API. Vérifie que Flask tourne sur le port 8000.", true);
    }
}

function creerCarte(anime) {
    const carte = $("modele-carte").content.firstElementChild.cloneNode(true);
    colorier(carte, anime.genres);
    carte.querySelector(".carte__type").textContent = TYPES[anime.type] ?? anime.type ?? "Inconnu";
    carte.querySelector(".carte__note").textContent = note(anime.note_moyenne);
    carte.querySelector(".carte__details").textContent = `${episodes(anime.nb_episodes)} ép., ${nombre(anime.nb_membres)} membres`;
    etiquettes(carte.querySelector(".etiquettes"), anime.genres, 3);

    const bouton = carte.querySelector(".carte__titre button");
    bouton.textContent = anime.nom;
    bouton.onclick = () => ouvrirFiche(anime.id);
    return carte;
}

/*  Fiche et recommandations  */
async function ouvrirFiche(id) {
    animeOuvert = id;
    $("fiche-recos").replaceChildren();
    message("fiche-statut");
    if (!$("fiche").open) $("fiche").showModal();
    $("fiche").scrollTop = 0;

    try {
        const anime = await api(`/api/animes/${id}`);
        if (id !== animeOuvert) return;
        colorier($("fiche-entete"), anime.genres);
        $("fiche-type").textContent = TYPES[anime.type] ?? anime.type ?? "Inconnu";
        $("fiche-titre").textContent = anime.nom;
        $("fiche-note").textContent = note(anime.note_moyenne);
        $("fiche-episodes").textContent = episodes(anime.nb_episodes);
        $("fiche-membres").textContent = nombre(anime.nb_membres);
        etiquettes($("fiche-genres"), anime.genres);
        chargerRecommandations();
    } catch {
        $("fiche-titre").textContent = "Anime introuvable";
    }
}

function creerOnglets() {
    $("fiche-methodes").replaceChildren(...METHODES.map((methode) => {
        const bouton = creer("button", "onglet", methode.libelle);
        bouton.type = "button";
        bouton.dataset.id = methode.id;
        bouton.setAttribute("aria-pressed", methode.id === methodeChoisie);
        bouton.onclick = () => {
            methodeChoisie = methode.id;
            document.querySelectorAll(".onglet").forEach((o) => o.setAttribute("aria-pressed", o.dataset.id === methodeChoisie));
            chargerRecommandations();
        };
        return bouton;
    }));
}

async function chargerRecommandations() {
    const id = animeOuvert;
    const methode = methodeChoisie;
    $("fiche-recos").replaceChildren();
    message("fiche-statut", "Calcul des recommandations…");

    try {
        const donnees = await api(`/api/animes/${id}/recommandations`, { methode, limit: 10 });
        if (id !== animeOuvert || methode !== methodeChoisie) return;
        const recos = donnees.recommandations;
        message("fiche-statut", recos.length ? `${recos.length} propositions calculées en ${duree(donnees.temps_ms)}` : "Aucune recommandation trouvée.");
        $("fiche-recos").replaceChildren(...recos.map(creerReco));
    } catch (erreur) {
        if (id !== animeOuvert || methode !== methodeChoisie) return;
        const absente = erreur.status === 404;
        message("fiche-statut", absente ? "Cette méthode n'est pas encore disponible." : "Erreur pendant le calcul.", !absente);
    }
}

function creerReco({ anime, score, genres_communs: communs }) {
    const ligne = creer("li", "reco");
    const bouton = creer("button", "", anime.nom);
    bouton.type = "button";
    bouton.onclick = () => ouvrirFiche(anime.id);

    const barre = creer("span", "reco__barre");
    barre.append(creer("span"));
    barre.firstChild.style.width = `${Math.round(score * 100)}%`;
    const detail = creer("div", "reco__detail");
    detail.append(barre, creer("span", "", communs.length ? `En commun : ${communs.join(", ")}` : "Aucun genre en commun"));

    ligne.append(bouton, creer("span", "reco__score", `${Math.round(score * 100)} %`), detail);
    return ligne;
}

/* Performances*/
async function chargerMesures() {
    message("message-mesures", "Chargement…");
    try {
        const resume = await api("/api/mesures/resume");
        const vide = Object.keys(resume).length === 0;
        message("message-mesures", vide ? "Aucune mesure pour l'instant. Ouvre la fiche d'un anime pour en créer." : "");
        $("cartes-mesures").replaceChildren(...Object.entries(resume).map(([id, stats]) => creerCartePerf(id, stats)));
        dessinerGraphique(resume);
    } catch {
        message("message-mesures", "Impossible de charger les mesures.", true);
    }
}

const libelleMethode = (id) => METHODES.find((m) => m.id === id)?.libelle ?? id;

function creerCartePerf(id, stats) {
    const carte = creer("article", "perf");
    carte.append(creer("p", "perf__methode", libelleMethode(id)), creer("p", "perf__valeur", duree(stats.temps_moyen_ms)));

    const liste = creer("dl");
    [["Médiane", duree(stats.temps_median_ms)],
     ["Écart-type", duree(stats.ecart_type_ms)], ["Appels", nombre(stats.nb_appels)]]
        .forEach(([nom, valeur]) => {
            const bloc = creer("div");
            bloc.append(creer("dt", "", nom), creer("dd", "", valeur));
            liste.append(bloc);
        });
    carte.append(liste);
    return carte;
}

function dessinerGraphique(resume) {
    if (typeof Chart === "undefined") return message("message-mesures", "Chart.js n'a pas pu être chargé.", true);

    const couleurs = ["#ff7aa8", "#7ad7ff", "#ffd166"];
    const mesures = [["Min", "temps_min_ms"], ["Médiane", "temps_median_ms"], ["Moyenne", "temps_moyen_ms"],  ["Max", "temps_max_ms"]];

    Chart.defaults.color = "#b3add9";
    Chart.defaults.font.family = "'Zen Kaku Gothic New', system-ui, sans-serif";
    graphique?.destroy();
    graphique = new Chart($("graphique-mesures"), {
        type: "bar",
        data: {
            labels: mesures.map(([nom]) => nom),
            datasets: Object.keys(resume).map((id, i) => ({
                label: libelleMethode(id),
                data: mesures.map(([, cle]) => resume[id][cle]),
                backgroundColor: couleurs[i % couleurs.length],
                borderRadius: 6,
            })),
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { grid: { display: false } },
                y: { beginAtZero: true, grid: { color: "#3a3370" }, title: { display: true, text: "Temps (ms)" } },
            },
        },
    });
}

/*  Démarrage */
$("formulaire-recherche").onsubmit = (e) => { e.preventDefault(); chargerCatalogue(); };
$("recherche").oninput = () => { clearTimeout(minuteur); minuteur = setTimeout(chargerCatalogue, 300); };
$("filtre-genre").onchange = chargerCatalogue;
$("filtre-type").onchange = chargerCatalogue;
$("bouton-actualiser").onclick = chargerMesures;

$("fiche-fermer").onclick = () => $("fiche").close();
$("fiche").onclose = chargerMesures;
$("fiche").onclick = (e) => {
    const zone = $("fiche").getBoundingClientRect();
    const dehors = e.clientX < zone.left || e.clientX > zone.right || e.clientY < zone.top || e.clientY > zone.bottom;
    if (dehors) $("fiche").close();
};

creerOnglets();
chargerStats();
chargerGenres();
chargerCatalogue();
chargerMesures();