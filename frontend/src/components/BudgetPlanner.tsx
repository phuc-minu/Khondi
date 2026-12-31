"use client";

import { useAuth } from "@clerk/nextjs";
import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  budgetError, estimateRequest, failureMessage, fieldErrors, unavailable, upstreamAnswer,
  type BudgetError, type BudgetEstimate,
} from "../lib/budget-estimate";
import { anywhereReportAnswer, type AnywhereReport } from "../lib/anywhere";
import { resolveReportSession } from "../lib/anywhere-session";
import { countryQuestion, listCountry, type CountryQuestion } from "../lib/countries";
import { AnywhereResults } from "./AnywhereResults";
import { budgetDifference, EstimateDetails } from "./BudgetEstimateDetails";
import { formatUsdCents } from "../lib/money";
import { LinkButton } from "./LinkButton";
import buttons from "./LinkButton.module.css";
import shared from "./BudgetStarter.module.css";
import styles from "./BudgetPlanner.module.css";

const fields = {
  origin: { label: "Leaving from (U.S. city or airport)", type: "text", initial: "" },
  destination: { label: "Destination (optional)", type: "text", initial: "", optional: true },
  start_date: { label: "Start date", type: "date", initial: "" },
  end_date: { label: "End date", type: "date", initial: "" },
  adults: { label: "Adults", type: "number", initial: "2" },
  children: { label: "Children", type: "number", initial: "0" },
  budget_usd: { label: "Your total budget (USD)", type: "number", initial: "" },
} as const;
const fieldNames = ["origin", "destination", "start_date", "end_date", "adults", "children", "budget_usd"] as const;

function EstimateReport({ result, onChangeTrip }: { result: BudgetEstimate; onChangeTrip: () => void }) {
  const [selected, setSelected] = useState<number>();
  const heading = useRef<HTMLHeadingElement>(null);
  const lastSelected = useRef<number>(undefined);
  const cardButtons = useRef<Array<HTMLButtonElement | null>>([]);
  const multiple = result.options.length > 1;
  const option = multiple && selected === undefined ? undefined : result.options[selected ?? 0];

  useEffect(() => {
    if (selected === undefined && lastSelected.current !== undefined) {
      cardButtons.current[lastSelected.current]?.focus();
    } else {
      heading.current?.focus();
    }
  }, [selected]);

  return <>
    <h2 ref={heading} tabIndex={-1}>{multiple ? option?.destination ?? "Your destination options" : "Your estimate"}</h2>
    {option ? <>
      {multiple && <button type="button" className={`${buttons.button} ${buttons.secondary}`}
        onClick={() => setSelected(undefined)}>Back to destination options</button>}
      {!multiple && <h3>{option.destination}</h3>}
      <p>{option.summary}</p>
      <EstimateDetails estimate={option} />
    </> : <>
      <p>Your budget is {formatUsdCents(result.budget_cents)}.</p>
      <ul className={styles.options} role="list" aria-label="Destination estimates">
        {result.options.map((entry, index) => <li key={entry.destination}>
          <h3><button type="button" className={styles.disclosure} ref={(element) => { cardButtons.current[index] = element; }}
            onClick={() => { lastSelected.current = index; setSelected(index); }}>{entry.destination}</button></h3>
          <p>{entry.summary}</p>
          <p><strong>{formatUsdCents(entry.total_cents)}</strong> · {budgetDifference(entry)}</p>
          <p>{entry.label}</p>
        </li>)}
      </ul>
    </>}
    <button type="button" className={`${buttons.button} ${buttons.secondary}`} onClick={onChangeTrip}>Change trip details</button>
  </>;
}

type ReportRequest = { sessionId: string | undefined; controller: AbortController };
type ReportOutcome = { report: AnywhereReport; sessionId: string | undefined };

export function BudgetPlanner({ useAnywhere }: { useAnywhere: boolean }): React.ReactElement {
  const { sessionId } = useAuth();
  const [values, setValues] = useState<Record<(typeof fieldNames)[number], string>>({
    origin: fields.origin.initial, destination: fields.destination.initial,
    start_date: fields.start_date.initial, end_date: fields.end_date.initial,
    adults: fields.adults.initial, children: fields.children.initial, budget_usd: fields.budget_usd.initial,
  });
  const [pending, setPending] = useState(false);
  const [outcome, setOutcome] = useState<BudgetEstimate | BudgetError | ReportOutcome>();
  const [country, setCountry] = useState<string>();
  const [question, setQuestion] = useState<CountryQuestion>();
  const useTyped = useRef<string>(undefined);
  const pendingReport = useRef<ReportRequest>(null);
  const notice = useRef<HTMLParagraphElement>(null);
  const originInput = useRef<HTMLInputElement>(null);
  const destinationInput = useRef<HTMLInputElement>(null);
  const questionHeading = useRef<HTMLHeadingElement>(null);
  const result = outcome && "options" in outcome ? outcome : undefined;
  const report = outcome && "report" in outcome && resolveReportSession(outcome.sessionId, sessionId) !== null
    ? outcome.report : undefined;
  const error = outcome && "code" in outcome ? outcome : undefined;
  const retry = error && (
    error.code === "estimate_incomplete" || (!country && error.code === "auth_not_configured") ||
    (error.code === "provider_unavailable" && error.reason !== "paused")
  );
  const failedCountry = country && (retry || error?.code === "auth_not_configured") ? country : undefined;

  useEffect(() => {
    if (error) notice.current?.focus();
  }, [error]);

  useEffect(() => {
    if (question) questionHeading.current?.focus();
  }, [question]);

  useEffect(() => {
    const request = pendingReport.current;
    if (request) {
      const next = resolveReportSession(request.sessionId, sessionId);
      if (next === null) {
        request.controller.abort();
        pendingReport.current = null;
        setPending(false);
      } else {
        request.sessionId = next;
      }
    }
    setOutcome((current) => {
      if (!current || !("report" in current)) return current;
      const next = resolveReportSession(current.sessionId, sessionId);
      if (next === null) return undefined;
      return next === current.sessionId ? current : { ...current, sessionId: next };
    });
  }, [sessionId]);

  useEffect(() => () => pendingReport.current?.controller.abort(), []);

  function changeTrip() {
    setOutcome(undefined);
    requestAnimationFrame(() => originInput.current?.focus());
  }

  function chooseDestination(destination: string, keepTyped = false) {
    useTyped.current = keepTyped ? destination : undefined;
    setValues((current) => ({ ...current, destination }));
    setQuestion(undefined);
    destinationInput.current?.focus();
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const trip = estimateRequest().safeParse({
      ...values, adults: Number(values.adults),
      children: values.children === "" ? NaN : Number(values.children), budget_usd: Number(values.budget_usd),
    });
    if (!trip.success) {
      setOutcome({ code: "invalid_input", fields: fieldErrors(trip.error.issues) });
      return;
    }

    const { destination } = trip.data;
    const nextQuestion = useAnywhere && destination && useTyped.current !== values.destination
      ? countryQuestion(destination) : undefined;
    if (nextQuestion) {
      setOutcome(undefined);
      setQuestion(nextQuestion);
      return;
    }
    setQuestion(undefined);
    const nextCountry = useAnywhere && destination ? listCountry(destination) : undefined;
    setCountry(nextCountry);
    const anywhere = useAnywhere && (destination === null || nextCountry !== undefined);
    if (anywhere && sessionId === null) {
      setOutcome({ code: "unauthenticated", message: "Sign in to get an estimate." });
      return;
    }

    setOutcome(undefined);
    setPending(true);
    const request = anywhere ? { sessionId: sessionId ?? undefined, controller: new AbortController() } : undefined;
    if (request) pendingReport.current = request;
    const controller = request?.controller;
    try {
      const response = await fetch(anywhere ? "/api/budget/anywhere" : "/api/budget", {
        method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(trip.data),
        signal: controller?.signal,
      });
      const payload: unknown = await response.json();
      const localError = response.status === 422 ? budgetError.safeParse(payload).data : undefined;
      if (controller?.signal.aborted) return;
      const answer = anywhere ? anywhereReportAnswer(response.status, payload) : upstreamAnswer(response.status, payload);
      setOutcome(answer && "report_token" in answer ? { report: answer, sessionId: request?.sessionId } :
        answer ?? (localError?.code === "invalid_input" ? localError : unavailable));
    } catch (failure) {
      if (controller?.signal.aborted) return;
      if (!(failure instanceof TypeError || failure instanceof SyntaxError)) throw failure;
      setOutcome(unavailable);
    } finally {
      if (!controller?.signal.aborted) {
        pendingReport.current = null;
        setPending(false);
      }
    }
  }

  return (
    <article className={styles.page}>
      <h1>Get an AI trip estimate</h1>
      <div className={shared.starter}>
        <p className="visually-hidden" role="status">{pending ? "Getting your estimate…" : ""}</p>
        <form hidden={Boolean(result || report)} aria-busy={pending} noValidate autoComplete="off" onSubmit={submit}>
          {error && <p ref={notice} tabIndex={-1} role="alert" className={shared.error}>
            {failedCountry ? `We couldn't get five city estimates for ${failedCountry}.` : failureMessage(error)}
            {error.code === "invalid_input" && <span className="visually-hidden">
              {" "}{error.fields.map((issue) => issue.message).join(" ")}
            </span>}
            {error.code === "limit_reached" && error.reason === "daily" && (
              <> Try again after <time dateTime={error.resets_at}>{new Date(error.resets_at).toLocaleString()}</time>.</>
            )}
          </p>}
          {question && <section className={styles.question} aria-labelledby="destination-question">
            <h2 id="destination-question" ref={questionHeading} tabIndex={-1}>{question.title}</h2>
            <div className={shared.actions}>
              {question.choices.map((choice) => <button key={choice} type="button" className={`${buttons.button} ${buttons.secondary}`}
                onClick={() => chooseDestination(choice)}>{choice}</button>)}
              {question.allowTyped && <button type="button" className={`${buttons.button} ${buttons.secondary}`}
                onClick={() => chooseDestination(values.destination, true)}>{`No, use "${values.destination}"`}</button>}
            </div>
          </section>}
          <fieldset className={shared.fields} disabled={pending} aria-label="Trip details">
            {fieldNames.map((name) => {
              const field = fields[name];
              const id = `budget-${name}`;
              const message = error?.code === "invalid_input" && error.fields.find((issue) => issue.field === name)?.message;
              return (
                <InputField key={name} id={id} field={field} message={message || undefined}
                  hint={name === "destination" ? (useAnywhere
                    ? "Enter a city for one estimate or a country for five city ideas. Leave blank for five ideas anywhere."
                    : "Leave blank for five ideas") : undefined}
                  value={values[name]} inputRef={name === "origin" ? originInput : name === "destination" ? destinationInput : undefined}
                  onChange={(value) => {
                    if (name === "destination") {
                      useTyped.current = undefined;
                      setQuestion(undefined);
                      if (failedCountry) setOutcome(undefined);
                    }
                    setValues((current) => ({ ...current, [name]: value }));
                  }} />
              );
            })}
            <p>Phrundi sends your trip details to an AI provider to generate your estimate.</p>
            <div className={shared.actions}>
              <button type="submit" className={`${buttons.button} ${buttons.primary}`}>
                {pending ? "Getting your estimate…" : "Get my estimate"}
              </button>
              {retry && <button type="submit" className={`${buttons.button} ${buttons.secondary}`}>Try again</button>}
              {failedCountry && <button type="button" className={`${buttons.button} ${buttons.secondary}`}
                onClick={() => { setOutcome(undefined); destinationInput.current?.focus(); }}>Enter a city</button>}
              {error?.code === "unauthenticated" && <LinkButton href="/login?redirect_url=%2Fbudget" variant="secondary" prefetch={false}>Sign in again</LinkButton>}
            </div>
          </fieldset>
        </form>
        {result && <EstimateReport result={result} onChangeTrip={changeTrip} />}
        {report && <AnywhereResults key={report.report_id} report={report} country={country} onChangeTrip={changeTrip}
          onSessionExpired={setOutcome} />}
      </div>
      <noscript><p>JavaScript is required to get an estimate.</p></noscript>
    </article>
  );
}

function InputField({ id, field, hint, message, value, inputRef, onChange }: {
  id: string;
  field: (typeof fields)[keyof typeof fields];
  hint: string | undefined;
  message: string | undefined;
  value: string;
  inputRef: React.Ref<HTMLInputElement> | undefined;
  onChange: (value: string) => void;
}) {
  const description = [hint && `${id}-hint`, message && `${id}-error`].filter(Boolean).join(" ");
  return <>
    <label htmlFor={id}>{field.label}</label>
    {hint && <p id={`${id}-hint`} className={styles.hint}>{hint}</p>}
    <input id={id} ref={inputRef} type={field.type} value={value} required={!("optional" in field)} onChange={(event) => onChange(event.target.value)}
      aria-invalid={message ? true : undefined} aria-describedby={description || undefined} />
    {message && <p id={`${id}-error`} className={shared.error}>{message}</p>}
  </>;
}
