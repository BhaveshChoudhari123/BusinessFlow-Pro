import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { ArrowRight, ShieldCheck, Layers, CheckCircle2 } from "lucide-react";
import { api, client, Busy, Button, label } from "./components/ui";
export function Brand() {
  return (
    <div className="brand">
      <img src="/mark.svg" alt="" />
      <span>
        BusinessFlow <em>Pro</em>
      </span>
    </div>
  );
}
export function Auth() {
  const [type, token] = location.hash.slice(1).split("=");
  const [mode, s] = useState(
    ["verify", "invite", "reset"].includes(type) ? type : "login",
  );
  const {
    register,
    handleSubmit,
    reset,
    formState: { isSubmitting },
  } = useForm();
  const [error, show] = useState(""),
    [notice, flash] = useState("");
  const change = (m: string) => {
    reset();
    show("");
    flash("");
    s(m);
    history.replaceState({}, "", "/");
  };
  const configs: any = {
    login: [
      "Welcome back",
      "Sign in to your workspace",
      "email password code? remember?",
      "Sign in",
    ],
    register: [
      "Create a workspace",
      "Start with an empty company",
      "name company email password",
      "Create account",
    ],
    forgot: [
      "Reset password",
      "Enter your account email",
      "email",
      "Send reset link",
    ],
    verify: ["Verify email", "Confirm your personal link", "", "Confirm email"],
    reset: [
      "Choose a password",
      "Use at least 10 characters",
      "password",
      "Reset password",
    ],
    invite: [
      "Join your team",
      "Existing members should enter their current password",
      "name password code?",
      "Accept invitation",
    ],
  };
  const [heading, sub, fields, action] = configs[mode];
  const onSave = handleSubmit(async (d) => {
    try {
      show("");
      flash("");
      if (d.email && !z.email().safeParse(d.email).success)
        throw Error("Enter a valid email address");
      if (token && ["verify", "reset", "invite"].includes(mode))
        d.token = token;
      if ("remember" in d) d.remember = !!d.remember;
      await api("auth/" + mode, d);
      if (["forgot", "reset", "verify"].includes(mode)) {
        change("login");
        flash(
          mode === "forgot"
            ? "If registered, a link is on its way. Check your inbox."
            : mode === "reset"
              ? "Password changed. Sign in again."
              : "Email verified.",
        );
        if (mode === "verify") client.invalidateQueries();
      } else {
        history.replaceState({}, "", "/");
        location.assign("/dashboard");
      }
    } catch (e: any) {
      show(e.message);
    }
  });
  return (
    <main className="auth">
      <section className="authArt">
        <Brand />
        <div>
          <div className="artIcon">
            <Layers size={42} />
          </div>
          <h1>
            One platform.
            <br />
            Complete business
            <br />
            <span>control.</span>
          </h1>
          <p>
            Manage orders, stock and payments together. Trace every settlement
            back to the sale.
          </p>
        </div>
        <small>
          <ShieldCheck size={17} /> Company-specific workspaces
        </small>
      </section>
      <section className="authForm">
        <form onSubmit={onSave} key={mode}>
          <Brand />
          <h1>{heading}</h1>
          <p className="sub">{sub}</p>
          {fields
            .split(" ")
            .filter(Boolean)
            .map((raw) => {
              const f = raw.replace("?", "");
              return (
                <label key={raw} className={f === "remember" ? "tick" : ""}>
                  {(
                    {
                      name: "Full name",
                      company: "Company name",
                      password:
                        mode === "register"
                          ? "Password (10+ characters)"
                          : "Password",
                      code: "Authenticator code (if enabled)",
                      remember: "Remember me",
                    } as any
                  )[f] || label(f)}
                  <input
                    {...register(f)}
                    type={
                      f === "remember"
                        ? "checkbox"
                        : ["email", "password"].includes(f)
                          ? f
                          : "text"
                    }
                    required={!raw.endsWith("?")}
                    minLength={f === "password" ? 10 : undefined}
                    autoComplete={
                      f === "password"
                        ? "current-password"
                        : f === "email"
                          ? "email"
                          : "off"
                    }
                  />
                </label>
              );
            })}
          {error && (
            <div role="alert" className="error">
              {error}
            </div>
          )}
          {notice && <div className="notice">{notice}</div>}
          <Button disabled={isSubmitting}>
            {isSubmitting ? (
              <Busy />
            ) : (
              <>
                {action}
                <ArrowRight />
              </>
            )}
          </Button>
          <div className="between">
            {mode === "login" ? (
              <>
                <button
                  type="button"
                  className="link"
                  onClick={() => change("forgot")}
                >
                  Forgot password?
                </button>
                <button
                  type="button"
                  className="link"
                  onClick={() => change("register")}
                >
                  Create account
                </button>
              </>
            ) : (
              <button
                className="link"
                type="button"
                onClick={() => {
                  change("login");
                  location.assign("/");
                }}
              >
                Back to sign in
              </button>
            )}
          </div>
        </form>
      </section>
    </main>
  );
}
