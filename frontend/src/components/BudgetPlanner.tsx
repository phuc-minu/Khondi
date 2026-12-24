"use client";

import { Fragment, useEffect, useRef, useState, type FormEvent } from "react";
import {
  budgetError, estimateRequest, fieldErrors, unavailable, upstreamAnswer,
  type BudgetError, type BudgetEstimate, type BudgetOption,
} from "../lib/budget-estimate";
import { formatUsdCents } from "../lib/money";
import { LinkButton } from "./LinkButton";
import buttons from "./LinkButton.module.css";
import shared from "./BudgetStarter.module.css";
import styles from "./BudgetPlanner.module.css";

const fields = {
  origin: { label: "Leaving from (U.S. city or airport)", type: "text", initial: "" },
  destination: { label: "Destination (optional)", hint: "Leave blank for five ideas", type: "text", initial: "", optional: true },
  start_date: { label: "Start date", type: "date", initial: "" },
  end_date: { label: "End date", type: "date", initial: "" },
  adults: { label: "Adults", type: "number", initial: "2" },
  children: { label: "Children", type: "number", initial: "0" },
  budget_usd: { label: "Your total budget (USD)", type: "number", initial: "" },
} as const;
const fieldNames = ["origin", "destination", "start_date", "end_date", "adults", "children", "budget_usd"] as const;

function budgetDifference(estimate: BudgetOption) {
  const difference = formatUsdCents(Math.abs(estimate.difference_cents));
  return estimate.status === "on" ? "On budget" : `${estimate.status === "under" ? "Under" : "Over"} budget by ${difference}`;
}

function EstimateDetails({ estimate }: { estimate: BudgetOption }) {
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  return (
    <>
      <table className={styles.costs}>
        <caption>Estimated trip costs</caption>
        <thead><tr><th scope="col">Category</th><th scope="col">Amount</th><th scope="col">Basis</th></tr></thead>
        <tbody>
          {estimate.lines.map((line, index) => {
            const id = `budget-breakdown-${index}`;
            const open = Boolean(expanded[line.category]);
            return (
              <Fragment key={line.category}>
                <tr>
                  <th scope="row">{line.category}</th>
                  <td>{formatUsdCents(line.amount_cents)}</td>
                  <td>
                    {line.basis}
                    <button type="button" className={styles.disclosure} aria-label={`Breakdown for ${line.category}`}
                      aria-controls={id} aria-expanded={open}
                      onClick={() => setExpanded({ ...expanded, [line.category]: !open })}>
                      Breakdown
                    </button>
                  </td>
                </tr>
                <tr id={id} hidden={!open}>
                  <td colSpan={3} className={styles.breakdown}>
                    <p>{line.explanation}</p>
                    <h3>Illustrative breakdown</h3>
                    <ul>{line.breakdown.map((item, itemIndex) => (
                      <li key={itemIndex}>{item.label} <strong>{formatUsdCents(item.amount_cents)}</strong></li>
                    ))}</ul>
                  </td>
                </tr>
              </Fragment>
            );
          })}
        </tbody>
        <tfoot>
          <tr><th scope="row">Estimated trip total</th><td>{formatUsdCents(estimate.total_cents)}</td><td>{estimate.label}</td></tr>
        </tfoot>
      </table>
      <p><strong>{budgetDifference(estimate)}</strong></p>
      <h3>Assumptions</h3>
      <ul>{estimate.assumptions.map((text, index) => <li key={index}>{text}</li>)}</ul>
      <h3>Not included</h3>
      <ul>
        {estimate.not_included.map((text, index) => <li key={index}>{text}</li>)}
        <li>Check official sources for visa, health and safety information.</li>
      </ul>
    </>
  );
}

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

function failureMessage(error: BudgetError) {
  switch (error.code) {
    case "unauthenticated": return "Your session has ended. Sign in again to get your estimate.";
    case "invalid_input": return "Check the trip details.";
    case "limit_reached": return error.reason === "daily"
      ? "You've reached today's estimate limit."
      : "An estimate is already running. Wait for it to finish, then try again.";
    case "provider_unavailable": return error.reason === "paused"
      ? "Estimates are paused for now. Please try again later."
      : unavailable.message;
    case "auth_not_configured": return unavailable.message;
    case "estimate_incomplete": return "We couldn't complete this estimate.";
  }
}

export function BudgetPlanner(): React.ReactElement {
  const [values, setValues] = useState<Record<(typeof fieldNames)[number], string>>({
    origin: fields.origin.initial, destination: fields.destination.initial,
    start_date: fields.start_date.initial, end_date: fields.end_date.initial,
    adults: fields.adults.initial, children: fields.children.initial, budget_usd: fields.budget_usd.initial,
  });
  const [pending, setPending] = useState(false);
  const [outcome, setOutcome] = useState<BudgetEstimate | BudgetError>();
  const notice = useRef<HTMLParagraphElement>(null);
  const originInput = useRef<HTMLInputElement>(null);
  const result = outcome && "options" in outcome ? outcome : undefined;
  const error = outcome && "code" in outcome ? outcome : undefined;
  const retry = error && (
    error.code === "estimate_incomplete" || error.code === "auth_not_configured" ||
    (error.code === "provider_unavailable" && error.reason !== "paused")
  );

  useEffect(() => {
    if (error) notice.current?.focus();
  }, [error]);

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

    setOutcome(undefined);
    setPending(true);
    try {
      const response = await fetch("/api/budget", {
        method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(trip.data),
      });
      const payload: unknown = await response.json();
      const localError = response.status === 422 ? budgetError.safeParse(payload).data : undefined;
      setOutcome(upstreamAnswer(response.status, payload) ?? (localError?.code === "invalid_input" ? localError : unavailable));
    } catch (failure) {
      if (!(failure instanceof TypeError || failure instanceof SyntaxError)) throw failure;
      setOutcome(unavailable);
    } finally {
      setPending(false);
    }
  }

  return (
    <article className={styles.page}>
      <h1>Get an AI trip estimate</h1>
      <div className={shared.starter}>
        <p className="visually-hidden" role="status">{pending ? "Getting your estimate…" : ""}</p>
        <form hidden={Boolean(result)} aria-busy={pending} noValidate autoComplete="off" onSubmit={submit}>
          {error && <p ref={notice} tabIndex={-1} role="alert" className={shared.error}>
            {failureMessage(error)}
            {error.code === "invalid_input" && <span className="visually-hidden">
              {" "}{error.fields.map((issue) => issue.message).join(" ")}
            </span>}
            {error.code === "limit_reached" && error.reason === "daily" && (
              <> Try again after <time dateTime={error.resets_at}>{new Date(error.resets_at).toLocaleString()}</time>.</>
            )}
          </p>}
          <fieldset className={shared.fields} disabled={pending} aria-label="Trip details">
            {fieldNames.map((name) => {
              const field = fields[name];
              const id = `budget-${name}`;
              const message = error?.code === "invalid_input" && error.fields.find((issue) => issue.field === name)?.message;
              return (
                <InputField key={name} id={id} field={field} message={message || undefined}
                  value={values[name]} inputRef={name === "origin" ? originInput : undefined}
                  onChange={(value) => setValues({ ...values, [name]: value })} />
              );
            })}
            <p>Khondi sends your trip details to an AI provider to generate your estimate.</p>
            <div className={shared.actions}>
              <button type="submit" className={`${buttons.button} ${buttons.primary}`}>
                {pending ? "Getting your estimate…" : "Get my estimate"}
              </button>
              {retry && <button type="submit" className={`${buttons.button} ${buttons.secondary}`}>Try again</button>}
              {error?.code === "unauthenticated" && <LinkButton href="/login?redirect_url=%2Fbudget" variant="secondary" prefetch={false}>Sign in again</LinkButton>}
            </div>
          </fieldset>
        </form>
        {result && <EstimateReport result={result} onChangeTrip={() => {
          setOutcome(undefined);
          requestAnimationFrame(() => originInput.current?.focus());
        }} />}
      </div>
      <noscript><p>JavaScript is required to get an estimate.</p></noscript>
    </article>
  );
}

function InputField({ id, field, message, value, inputRef, onChange }: {
  id: string;
  field: (typeof fields)[keyof typeof fields];
  message: string | undefined;
  value: string;
  inputRef: React.Ref<HTMLInputElement> | undefined;
  onChange: (value: string) => void;
}) {
  const hint = "hint" in field ? field.hint : undefined;
  const description = [hint && `${id}-hint`, message && `${id}-error`].filter(Boolean).join(" ");
  return <>
    <label htmlFor={id}>{field.label}</label>
    {hint && <p id={`${id}-hint`} className={styles.hint}>{hint}</p>}
    <input id={id} ref={inputRef} type={field.type} value={value} required={!("optional" in field)} onChange={(event) => onChange(event.target.value)}
      aria-invalid={message ? true : undefined} aria-describedby={description || undefined} />
    {message && <p id={`${id}-error`} className={shared.error}>{message}</p>}
  </>;
}
