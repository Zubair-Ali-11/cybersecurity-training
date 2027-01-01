import { useState } from "react";
import { getBalance, deposit } from "./api.js";

function formatAmount(amount) {
  return Number(amount).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export default function Dashboard({ token }) {
  const [balance, setBalance] = useState(null);
  const [accountId, setAccountId] = useState(null);
  const [amount, setAmount] = useState("");
  const [balanceError, setBalanceError] = useState(null);
  const [depositError, setDepositError] = useState(null);
  const [depositMessage, setDepositMessage] = useState(null);
  const [checking, setChecking] = useState(false);
  const [depositing, setDepositing] = useState(false);

  async function refreshBalance() {
    setChecking(true);
    setBalanceError(null);
    try {
      const data = await getBalance(token);
      setBalance(data.balance);
      setAccountId(data.account_id);
    } catch (err) {
      setBalanceError(err.message);
    } finally {
      setChecking(false);
    }
  }

  async function handleDeposit(e) {
    e.preventDefault();
    setDepositError(null);
    setDepositMessage(null);
    setDepositing(true);
    try {
      const data = await deposit(token, Number(amount));
      setAmount("");
      setBalance(data.balance);
      setAccountId(data.account_id);
      setBalanceError(null);
      setDepositMessage("Your deposit has been added.");
    } catch (err) {
      setDepositError(err.message);
    } finally {
      setDepositing(false);
    }
  }

  return (
    <>
      <div className="page-heading">
        <h1>Overview</h1>
      </div>

      <div className="dashboard-grid">
        <section className="balance-card" aria-labelledby="balance-title">
          <div className="balance-card-top">
            <div className="balance-label">
              <span className="card-icon" aria-hidden="true">↗</span>
              <span id="balance-title">Available balance</span>
            </div>
          </div>

          <p className="balance-amount" aria-live="polite">
            {balance === null ? <span className="balance-placeholder">Rs. — — —</span> : (
              <>Rs. <span>{formatAmount(balance)}</span></>
            )}
          </p>
          {accountId !== null && <p className="balance-caption">Account ID {accountId}</p>}

          <div className="balance-card-bottom">
            <button className="button button-light" onClick={refreshBalance} disabled={checking}>
              <span aria-hidden="true">{checking ? "◌" : "↻"}</span>
              {checking ? "Checking…" : "Check balance"}
            </button>
          </div>
          {balanceError && <p className="inline-error balance-error" role="alert">{balanceError}</p>}
        </section>

        <section className="panel deposit-panel">
          <div className="section-heading">
            <h2>Deposit</h2>
            <span className="deposit-icon" aria-hidden="true">＋</span>
          </div>
          <form onSubmit={handleDeposit}>
            <label htmlFor="deposit-amount">Deposit amount</label>
            <div className="amount-field">
              <span aria-hidden="true">Rs.</span>
              <input
                id="deposit-amount"
                type="number"
                min="0.01"
                max="1000000"
                step="0.01"
                inputMode="decimal"
                placeholder="0.00"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                required
              />
            </div>
            <button className="button button-primary full-width" type="submit" disabled={depositing}>
              {depositing ? "Depositing…" : "Deposit"}
              {!depositing && <span aria-hidden="true">→</span>}
            </button>
          </form>
          {depositMessage && <p className="inline-success" role="status">{depositMessage}</p>}
          {depositError && <p className="inline-error" role="alert">{depositError}</p>}
        </section>
      </div>
    </>
  );
}
