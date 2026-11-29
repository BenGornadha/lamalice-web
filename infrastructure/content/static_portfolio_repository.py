from __future__ import annotations

from domain.portfolio import (
    CreatorProfile,
    EngineeringPillar,
    GameMetric,
    GameShowcase,
    NavigationItem,
    PortfolioContent,
    SectionCopy,
    SocialLink,
    StoreBadge,
)
from infrastructure.content.prompts_data import load_system_prompts

EMAIL_ADDRESS = 'lamalicecode@gmail.com'
YOUTUBE_URL = 'https://www.youtube.com/channel/UCKmnJcZ9f8G4W_oCHklv9Cw'
LINKEDIN_URL = 'https://www.linkedin.com/in/benjamin-gornadha-41879580/'
GITHUB_URL = 'https://github.com/BenGornadha'
DISCORD_URL = 'https://discord.gg/n2UgbWH2E'
DEFAULT_AVATAR_URL = (
    'https://yt3.googleusercontent.com/'
    'eAhbrzeyk_0_d9BgTRGQmVi5VISEaRefMyUhNDY1pweQomUSHafXYLoOk_7g_Jk_AWaRiSyj6HE=s900-c-k-c0x00ffffff-no-rj'
)


def _build_creator_profile() -> CreatorProfile:
    return CreatorProfile(
        site_name='LaMaliceCode',
        author_name='Benjamin Gornadha',
        handle='@LaMaliceCode',
        role_title='Software Engineer & Content Creator',
        brand_motto='Clean Code · SOLID · Architecture',
        headline='Du code propre, testé et pensé pour durer.',
        bio=(
            "Passionné par le Clean Code, les principes SOLID et l'architecture logicielle. "
            "Je partage mes retours d'expérience pour aider les développeurs à concevoir "
            "un code lisible, modulaire et maintenable — sans jamais s'ennuyer."
        ),
        profile_summary='Créateur Tech YouTube & artisan du code maintenable.',
        email=EMAIL_ADDRESS,
        default_avatar_url=DEFAULT_AVATAR_URL,
        keywords=('Clean Code', 'SOLID', 'SRP', 'Clean Architecture', 'TDD', 'Code Maintenable'),
        pillars=(
            EngineeringPillar(
                index='01 / PHILOSOPHIE',
                title='SOLID, SRP & Simplicité',
                description='Une classe, une responsabilité. Méthodes courtes, early return et zéro abstraction prématurée.',
            ),
            EngineeringPillar(
                index='02 / MÉTHODE',
                title='Clean Architecture & TDD',
                description='Domaine isolé, inversion de dépendances et cycle RED → GREEN → REFACTOR systématique.',
            ),
        ),
        youtube_url=YOUTUBE_URL,
        linkedin_url=LINKEDIN_URL,
        github_url=GITHUB_URL,
        footer_signature='Clean Code · SOLID · Clean Architecture',
    )


def _build_game_showcase() -> GameShowcase:
    return GameShowcase(
        name='Hero Line TD',
        category_badge='Side Project · Mobile Game',
        availability_badge='Gratuit sur Android & iOS',
        tagline='Line Tower Wars, version mobile.',
        quote="Chaque mob envoyé est un pari : moins d'or maintenant, plus d'or pour toujours.",
        description=(
            "Construis ton labyrinthe de tours, envoie des vagues de monstres chez ton adversaire "
            "et fais grimper tes revenus : chaque mob envoyé est un pari — moins d'or maintenant, "
            "plus d'or pour toujours. 10 héros, 6 éléments, 46 talents, 24 monstres, "
            "une campagne de 15 niveaux et du PvP en temps réel.\n\n"
            "Gratuit sur Android et iOS."
        ),
        discord_url=DISCORD_URL,
        store_badges=(
            StoreBadge(
                label='Disponible sur Google Play',
                url='https://play.google.com/store/apps/details?id=com.bengornadha.herolinetd',
                image_url='https://play.google.com/intl/en_us/badges/static/images/badges/fr_badge_web_generic.png',
                width=165,
                height=64,
                css_height='h-[62px] -my-[9px]',
            ),
            StoreBadge(
                label="Télécharger dans l'App Store",
                url='https://apps.apple.com/fr/app/hero-line-td-tower-defense/id6761715254',
                image_url='https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/fr-fr',
                width=132,
                height=44,
                css_height='h-[44px]',
            ),
            StoreBadge(
                label='Approved on PixelPicked',
                url='https://pixelpicked.com/game/1tD1LsRJHQh/hero-line-td',
                image_url='https://api.pixelpicked.com/api/badges/1tD1LsRJHQh/live.png',
                width=210,
                height=45,
                css_height='h-[44px]',
            ),
        ),
        metrics=(
            GameMetric(value='10', label='Héros jouables'),
            GameMetric(value='6', label='Éléments'),
            GameMetric(value='46', label='Talents'),
            GameMetric(value='24', label='Monstres'),
            GameMetric(value='15', label='Niveaux solo'),
            GameMetric(value='PvP', label='Temps réel'),
        ),
    )


def _build_navigation(game_name: str) -> tuple[NavigationItem, ...]:
    return (
        NavigationItem(label='À propos', anchor_id='hero'),
        NavigationItem(label='Vidéos', anchor_id='videos'),
        NavigationItem(label='Prompts IA', anchor_id='prompts'),
        NavigationItem(label=game_name, anchor_id='game'),
        NavigationItem(label='Contact', anchor_id='contact', is_primary=True),
    )


def _build_contact_links() -> tuple[SocialLink, ...]:
    return (
        SocialLink(label=EMAIL_ADDRESS, url=f'mailto:{EMAIL_ADDRESS}', icon='mail', variant='primary'),
        SocialLink(label='LinkedIn', url=LINKEDIN_URL, icon='north_east', variant='secondary'),
        SocialLink(label='GitHub', url=GITHUB_URL, icon='code', variant='secondary'),
        SocialLink(label='YouTube', url=YOUTUBE_URL, icon='play_circle', variant='secondary'),
        SocialLink(label='Discord', url=DISCORD_URL, icon='forum', variant='secondary'),
    )


class StaticPortfolioRepository:
    def load(self) -> PortfolioContent:
        profile = _build_creator_profile()
        game = _build_game_showcase()
        return PortfolioContent(
            page_title='LaMaliceCode — Clean Code, SOLID & Architecture Logicielle',
            meta_description=(
                "Portfolio de Benjamin Gornadha (@LaMaliceCode) : Clean Code, SOLID, SRP, "
                "Clean Architecture, TDD, vidéos YouTube et prompts système."
            ),
            profile=profile,
            navigation=_build_navigation(game.name),
            videos_copy=SectionCopy(
                eyebrow='YouTube · @LaMaliceCode',
                title='Dernières Vidéos',
                subtitle='Tutoriels et retours concrets sur le Clean Code, SOLID, la Clean Architecture, le TDD et les agents IA.',
            ),
            prompts_copy=SectionCopy(
                eyebrow='Boîte à outils IA',
                title='Mes Prompts Système',
                subtitle="Les instructions que j'injecte au quotidien dans mes assistants IA pour garantir un code propre, modulaire et testé.",
            ),
            prompts=load_system_prompts(),
            game=game,
            contact_copy=SectionCopy(
                eyebrow='Contact & Réseaux',
                title='Restons en contact',
                subtitle="Un projet d'architecture logicielle, une question Clean Code ou un retour sur mes vidéos ? Écris-moi.",
            ),
            contact_links=_build_contact_links(),
        )
