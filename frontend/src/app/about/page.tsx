import type { Metadata } from "next";
import styles from "./page.module.css";
import { LinkButton } from "../../components/LinkButton";
import { StepList } from "../../components/StepList";

export const metadata: Metadata = {
  title: "About",
  description: "Why Khondi plans around your budget, who it's for, and what's real today.",
};

export default function AboutPage(): React.ReactElement {
  return (
    <article className={styles.page}>
      <section className={styles.hero} aria-labelledby="about-title">
        <div>
          <h1 id="about-title">About Khondi</h1>
          <p className={styles.lead}>
            Khondi helps people plan trips that fit a real budget. We focus on practical day-by-day plans and clear cost
            estimates, and we&apos;re upfront about what we don&apos;t know.
          </p>
        </div>
        <div className={styles.heroArt} aria-hidden="true" data-testid="about-hero-art" />
      </section>

      <section className={styles.audience} aria-labelledby="about-audience">
        <h2 id="about-audience">Who it&apos;s for</h2>
        <p>
          Families, flexible travelers and anyone who plans around a budget and wants to see where the money goes before
          they commit.
        </p>
      </section>

      <section aria-labelledby="about-features">
        <h2 id="about-features" className={styles.featuresTitle}>What makes it different</h2>
        <ul className={styles.features} role="list">
          <li className={styles.feature}>You set the total first; plans are shaped to fit it.</li>
          <li className={styles.feature}>Each cost shows what it includes and excludes.</li>
          <li className={styles.feature}>Samples and estimates are always labeled as such.</li>
        </ul>
      </section>

      <section aria-labelledby="about-steps">
        <h2 id="about-steps">How it works</h2>
        <StepList />
      </section>

      <section className={styles.today} aria-labelledby="about-today">
        <h2 id="about-today">Where Khondi is today</h2>
        <p>
          Khondi is in early development. This site shows one sample New Orleans trip with illustrative costs. Nothing
          here is a real-time price, a booking or a guarantee that a place is open or available. Khondi doesn&apos;t sell or
          book travel. As live data sources are added, plans will show where their information came from and how current
          it is.
        </p>
        <div className={styles.actions}>
          <LinkButton href="/plan" variant="primary">Start planning</LinkButton>
          <LinkButton href="/trips/new-orleans-example" variant="secondary">See example trip</LinkButton>
        </div>
      </section>
    </article>
  );
}
