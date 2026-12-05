import Link from "next/link";
import styles from "./page.module.css";

type Category = "agents" | "models" | "research" | "products";

type Story = {
  id: number;
  title: string;
  link: string;
  published_at: string;
  summary: string;
  categories: string[];
  sources: string[];
};

type StoryResponse = {
  items: Story[];
  total: number;
  limit: number;
  offset: number;
};

type SearchParams = Promise<{
  category?: string;
  offset?: string;
}>;

const categories: { id: Category; label: string }[] = [
  { id: "agents", label: "Agentic AI" },
  { id: "models", label: "Models" },
  { id: "research", label: "Research" },
  { id: "products", label: "Products" },
];

const pageSize = 12;

export const dynamic = "force-dynamic";

async function getStories(
  category: Category | undefined,
  offset: number,
): Promise<StoryResponse> {
  const apiBase = process.env.API_URL ?? "http://127.0.0.1:8000";
  const url = new URL("/api/stories", apiBase);
  url.searchParams.set("limit", String(pageSize));
  url.searchParams.set("offset", String(offset));
  if (category) {
    url.searchParams.set("category", category);
  }

  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`News API returned HTTP ${response.status}`);
  }
  return response.json() as Promise<StoryResponse>;
}

function categoryHref(category?: Category, offset = 0): string {
  const params = new URLSearchParams();
  if (category) params.set("category", category);
  if (offset > 0) params.set("offset", String(offset));
  const query = params.toString();
  return query ? `/?${query}` : "/";
}

function formatDate(value: string): string {
  return new Intl.DateTimeFormat("en", {
    dateStyle: "medium",
    timeZone: "UTC",
  }).format(new Date(value));
}

function getStoryAccent(story: Story): string {
  if (story.categories.includes("agents")) return "agent";
  if (story.categories.includes("research")) return "research";
  if (story.categories.includes("models")) return "model";
  return "product";
}

export default async function Home({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const selectedCategory = categories.some(({ id }) => id === params.category)
    ? (params.category as Category)
    : undefined;
  const requestedOffset = Number.parseInt(params.offset ?? "0", 10);
  const offset =
    Number.isFinite(requestedOffset) && requestedOffset >= 0
      ? Math.floor(requestedOffset / pageSize) * pageSize
      : 0;

  let data: StoryResponse | undefined;
  let apiError: string | undefined;
  try {
    data = await getStories(selectedCategory, offset);
  } catch {
    apiError =
      "The news API is not reachable. Start the FastAPI backend and refresh this page.";
  }

  const stories = data?.items ?? [];
  const total = data?.total ?? 0;
  const nextOffset = offset + pageSize;
  const previousOffset = Math.max(0, offset - pageSize);

  return (
    <main className={styles.page}>
      <header className={styles.topbar}>
        <Link className={styles.wordmark} href="/">
          <span className={styles.wordmarkMark}>S</span>
          <span>signal<span className={styles.wordmarkDot}>.</span></span>
        </Link>
        <div className={styles.topbarNote}>
          <span className={styles.liveDot} />
          <span>Independent AI briefing</span>
        </div>
      </header>

      <section className={styles.hero}>
        <div className={styles.heroCopy}>
          <p className={styles.eyebrow}>THE DAILY SIGNAL · AI &amp; AGENTS</p>
          <h1>What matters<br />in AI, <em>today.</em></h1>
          <p className={styles.heroDescription}>
            A considered selection of research, model releases, and agentic
            systems — gathered from sources worth following.
          </p>
        </div>
        <div className={styles.issueCard}>
          <div className={styles.issueIcon} aria-hidden="true">✳</div>
          <p className={styles.issueLabel}>THE ARCHIVE</p>
          <p className={styles.issueValue}>
            {data ? String(total).padStart(2, "0") : "--"}
          </p>
          <p className={styles.issueCaption}>stories in this view</p>
          <div className={styles.issueRule} />
          <p className={styles.issueFootnote}>Curated from RSS sources</p>
        </div>
        <div className={styles.heroIndex} aria-hidden="true">01 / FIELD NOTES</div>
      </section>

      <section className={styles.archive} aria-labelledby="archive-title">
        <div className={styles.sectionHeading}>
          <div>
            <p className={styles.eyebrow}>SIGNAL, NOT NOISE</p>
            <h2 id="archive-title">The latest briefing</h2>
          </div>
          <p className={styles.resultCount}>
            {data ? `${total} ${total === 1 ? "STORY" : "STORIES"}` : "ARCHIVE"}
          </p>
        </div>

        <nav className={styles.filters} aria-label="Filter stories by topic">
          <Link
            className={`${styles.filter} ${!selectedCategory ? styles.filterActive : ""}`}
            href="/"
            aria-current={!selectedCategory ? "page" : undefined}
          >
            All topics
          </Link>
          {categories.map(({ id, label }) => (
            <Link
              className={`${styles.filter} ${selectedCategory === id ? styles.filterActive : ""}`}
              href={categoryHref(id)}
              key={id}
              aria-current={selectedCategory === id ? "page" : undefined}
            >
              {label}
            </Link>
          ))}
        </nav>

        {apiError ? (
          <div className={styles.notice} role="alert">
            <span className={styles.noticeMark}>!</span>
            <div>
              <h3>Briefing unavailable</h3>
              <p>{apiError}</p>
              <code>uvicorn api:app --reload</code>
            </div>
          </div>
        ) : stories.length === 0 ? (
          <div className={styles.emptyState}>
            <span className={styles.emptyGlyph} aria-hidden="true">○</span>
            <h3>No stories in this view yet.</h3>
            <p>Run the collector and save stories to SQLite to populate the archive.</p>
            <code>python news_collector.py --days 1 --save-to-db</code>
          </div>
        ) : (
          <div className={styles.storyGrid}>
            {stories.map((story, index) => (
              <article
                className={`${styles.storyCard} ${styles[getStoryAccent(story)]}`}
                key={story.id}
              >
                <div className={styles.cardTopline}>
                  <span className={styles.cardNumber}>
                    {String(offset + index + 1).padStart(2, "0")}
                  </span>
                  <time className={styles.cardDate} dateTime={story.published_at}>
                    {formatDate(story.published_at)}
                  </time>
                </div>
                <div className={styles.cardTags}>
                  {story.categories.map((category) => (
                    <span className={styles.tag} key={category}>{category}</span>
                  ))}
                </div>
                <h3 className={styles.storyTitle}>
                  <a href={story.link} target="_blank" rel="noreferrer">
                    {story.title}
                  </a>
                </h3>
                <p className={styles.storySummary}>{story.summary}</p>
                <div className={styles.cardFooter}>
                  <span className={styles.sourceName}>{story.sources.join(" · ")}</span>
                  <a
                    className={styles.readLink}
                    href={story.link}
                    target="_blank"
                    rel="noreferrer"
                    aria-label={`Read source for ${story.title}`}
                  >
                    Read source <span aria-hidden="true">↗</span>
                  </a>
                </div>
              </article>
            ))}
          </div>
        )}

        {data && total > pageSize && (
          <div className={styles.pagination}>
            {offset > 0 ? (
              <Link className={styles.pageLink} href={categoryHref(selectedCategory, previousOffset)}>
                ← Newer
              </Link>
            ) : <span />}
            <span className={styles.pageStatus}>
              {offset + 1}–{Math.min(offset + pageSize, total)} of {total}
            </span>
            {nextOffset < total ? (
              <Link className={styles.pageLink} href={categoryHref(selectedCategory, nextOffset)}>
                Older →
              </Link>
            ) : <span />}
          </div>
        )}
      </section>

      <footer className={styles.footer}>
        <span>Signal<span className={styles.wordmarkDot}>.</span> A personal AI research brief.</span>
        <span>Stories link to their original publishers.</span>
      </footer>
    </main>
  );
}
