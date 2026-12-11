/**
 * StreamTools Studio — Stripe Checkout Session Verified ZIP Delivery Worker
 * Zero fixed-cost digital delivery via Cloudflare Workers + KV.
 * Expects secret: env.STRIPE_RESTRICTED_KEY (rk_live_... with Checkout Sessions: Read)
 * Expects KV binding: env.PRODUCT_ZIPS
 */

const PRICE_MAP = Object.freeze({
  price_1UlTM2E4Icrc3aH0J5bhpqwA: {
    zipKey: "wheel_pro",
    filename: "01_StreamWheel_PRO.zip",
    title: "StreamWheel PRO — OBS Transparent Roulette, Slot & Gacha Widget",
  },
  price_1UlTMDE4Icrc3aH0umJOEdjq: {
    zipKey: "counter_pro",
    filename: "02_StreamCounterBoard_PRO.zip",
    title: "StreamCounter & Board PRO — 4-in-1 OBS Counter, Win/Streak & Queue Widget",
  },
  price_1UlTMEE4Icrc3aH06KlKzvZV: {
    zipKey: "vote_pro",
    filename: "04_StreamVoteHype_PRO.zip",
    title: "StreamVote & HypeGauge PRO — Live Chat Poll, Hype Gauge & VS Battle Widget",
  },
  price_1UlTMEE4Icrc3aH0ngkaV8kv: {
    zipKey: "bundle_pro",
    filename: "03_OBS_Streamer_CompletePack_PRO.zip",
    title: "All-In-One OBS Creator Pack PRO (Wheel + Counter + Bonus Ticker & RuleBoard)",
  },
});

const ZIP_CATALOG = Object.freeze({
  wheel_pro: {
    zipKey: "wheel_pro",
    filename: "01_StreamWheel_PRO.zip",
    title: "StreamWheel PRO — OBS Transparent Roulette, Slot & Gacha Widget",
  },
  counter_pro: {
    zipKey: "counter_pro",
    filename: "02_StreamCounterBoard_PRO.zip",
    title: "StreamCounter & Board PRO — 4-in-1 OBS Counter, Win/Streak & Queue Widget",
  },
  vote_pro: {
    zipKey: "vote_pro",
    filename: "04_StreamVoteHype_PRO.zip",
    title: "StreamVote & HypeGauge PRO — Live Chat Poll, Hype Gauge & VS Battle Widget",
  },
  bundle_pro: {
    zipKey: "bundle_pro",
    filename: "03_OBS_Streamer_CompletePack_PRO.zip",
    title: "All-In-One OBS Creator Pack PRO (Wheel + Counter + Bonus Ticker & RuleBoard)",
  },
});

const SESSION_ID_RE = /^cs_(live|test)_[A-Za-z0-9_]{10,200}$/;

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => {
    switch (ch) {
      case "&":
        return "&amp;";
      case "<":
        return "&lt;";
      case ">":
        return "&gt;";
      case '"':
        return "&quot;";
      case "'":
        return "&#39;";
      default:
        return ch;
    }
  });
}

function htmlResponse(html, status = 200) {
  return new Response(html, {
    status,
    headers: {
      "Content-Type": "text/html; charset=UTF-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

function renderStatusPage({ heading, headingJa, message, messageJa, buttonHref = "", buttonLabel = "", details = "" }) {
  const safeHeading = escapeHtml(heading);
  const safeHeadingJa = escapeHtml(headingJa);
  const safeMessage = escapeHtml(message);
  const safeMessageJa = escapeHtml(messageJa);
  const btnHtml = buttonHref
    ? `<a class="btn" href="${escapeHtml(buttonHref)}">${escapeHtml(buttonLabel)}</a>`
    : "";
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${safeHeading} | StreamTools Studio</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif;
      background: radial-gradient(circle at 20% 10%, #1e293b 0%, #050811 72%);
      color: #f8fafc; line-height: 1.65; min-height: 100vh;
      display: flex; align-items: center; justify-content: center; padding: 24px 16px;
    }
    .card {
      width: min(680px, 100%); background: rgba(15, 23, 42, 0.96);
      border: 2px solid #00f0ff; border-radius: 22px; padding: 30px 26px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.65);
    }
    .pill {
      display: inline-block; background: linear-gradient(90deg, #ec4899, #f97316);
      color: #fff; font-size: 0.78rem; font-weight: 900; padding: 4px 14px; border-radius: 999px; margin-bottom: 12px;
    }
    h1 { font-size: 1.5rem; margin-bottom: 6px; color: #fff; }
    .sub-ja { font-size: 0.95rem; color: #fde047; font-weight: 700; margin-bottom: 14px; }
    p { font-size: 0.94rem; color: #cbd5e1; margin-bottom: 10px; }
    .btn {
      display: inline-block; text-decoration: none; text-align: center;
      background: linear-gradient(90deg, #facc15, #f97316); color: #090d16;
      font-weight: 900; font-size: 1rem; padding: 14px 24px; border-radius: 14px;
      margin: 16px 0; box-shadow: 0 8px 24px rgba(249, 115, 22, 0.35);
    }
    .box {
      background: rgba(9, 13, 24, 0.85); border: 1px solid #334155;
      border-radius: 14px; padding: 16px 18px; margin-top: 16px; font-size: 0.86rem; color: #cbd5e1;
    }
    .box h2 { font-size: 0.98rem; color: #38bdf8; margin-bottom: 8px; }
    ol { padding-left: 20px; }
    li { margin-bottom: 5px; }
    code { background: #0f172a; color: #4ade80; padding: 2px 6px; border-radius: 5px; }
    .foot { margin-top: 18px; font-size: 0.78rem; color: #94a3b8; }
    .foot a { color: #38bdf8; }
  </style>
</head>
<body>
  <div class="card">
    <span class="pill">StreamTools Studio — Digital Delivery</span>
    <h1>${safeHeading}</h1>
    <div class="sub-ja">${safeHeadingJa}</div>
    <p>${safeMessage}</p>
    <p style="font-size:0.86rem;color:#94a3b8;">${safeMessageJa}</p>
    ${btnHtml}
    ${details}
    <div class="foot">
      Need help? / お問い合わせ: <a href="mailto:studyhelperproject@gmail.com">studyhelperproject@gmail.com</a>
      &nbsp;|&nbsp;
      <a href="https://studyhelperproject.github.io/trend-minigames/en/">StreamTools Storefront</a>
    </div>
  </div>
</body>
</html>`;
}

function resolvePurchasedItem(session) {
  const lineItem = session?.line_items?.data?.[0];
  const price = lineItem?.price;
  const priceId = price?.id;
  if (priceId && PRICE_MAP[priceId]) {
    return PRICE_MAP[priceId];
  }
  const zipKey = price?.metadata?.zip_key || session?.metadata?.zip_key;
  if (zipKey && ZIP_CATALOG[zipKey]) {
    return ZIP_CATALOG[zipKey];
  }
  return null;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405 });
    }

    if (url.pathname === "/health") {
      return new Response(
        JSON.stringify({
          ok: true,
          service: "streamtools-delivery",
          configuredPrices: Object.keys(PRICE_MAP).length,
        }),
        {
          status: 200,
          headers: {
            "Content-Type": "application/json; charset=UTF-8",
            "Cache-Control": "no-store",
          },
        }
      );
    }

    if (url.pathname !== "/download") {
      return new Response("Not Found", { status: 404 });
    }

    const sessionId = (url.searchParams.get("session_id") || "").trim();
    if (!SESSION_ID_RE.test(sessionId)) {
      return htmlResponse(
        renderStatusPage({
          heading: "Invalid Download Link",
          headingJa: "無効なダウンロードリンクです",
          message: "Missing or malformed Stripe checkout session_id.",
          messageJa: "決済セッションIDが指定されていないか、形式が正しくありません。決済完了メールまたは購入完了ページから再度アクセスしてください。",
        }),
        400
      );
    }

    if (!env.STRIPE_RESTRICTED_KEY) {
      console.error(JSON.stringify({ event: "missing_stripe_restricted_key" }));
      return htmlResponse(
        renderStatusPage({
          heading: "Delivery Service Temporarily Unavailable",
          headingJa: "現在ダウンロードシステムを準備中です",
          message: "Server configuration is pending. Please contact support with your Stripe receipt.",
          messageJa: "サーバー設定が完了していません。購入領収書を添えてサポートまでご連絡ください。",
        }),
        503
      );
    }

    let stripeRes;
    try {
      stripeRes = await fetch(
        `https://api.stripe.com/v1/checkout/sessions/${encodeURIComponent(sessionId)}?expand[]=line_items`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${env.STRIPE_RESTRICTED_KEY}`,
          },
        }
      );
    } catch (err) {
      console.error(JSON.stringify({ event: "stripe_fetch_error", message: String(err) }));
      return htmlResponse(
        renderStatusPage({
          heading: "Verification Network Error",
          headingJa: "決済確認中に通信エラーが発生しました",
          message: "Could not reach payment verification server. Please refresh in a few seconds.",
          messageJa: "数秒待ってからページを再読み込みしてください。",
        }),
        502
      );
    }

    if (!stripeRes.ok) {
      console.error(JSON.stringify({ event: "stripe_verify_failed", status: stripeRes.status }));
      return htmlResponse(
        renderStatusPage({
          heading: "Order Could Not Be Verified",
          headingJa: "注文情報を確認できませんでした",
          message: "This checkout session could not be verified. Please check your link or contact support.",
          messageJa: "この決済セッションを確認できませんでした。URLをご確認いただくかサポートへお問い合わせください。",
        }),
        403
      );
    }

    const session = await stripeRes.json();
    if (session?.payment_status !== "paid") {
      console.info(JSON.stringify({ event: "payment_not_paid", payment_status: session?.payment_status || "unknown" }));
      return htmlResponse(
        renderStatusPage({
          heading: "Payment Not Completed Yet",
          headingJa: "決済完了の確認中です",
          message: "Your payment has not cleared yet. Please refresh this page in a few seconds.",
          messageJa: "決済の完了反映待ちです。数秒後に再読み込みをお試しください。",
          buttonHref: `/download?session_id=${encodeURIComponent(sessionId)}`,
          buttonLabel: "🔄 Refresh Status / 状態を更新",
        }),
        402
      );
    }

    const item = resolvePurchasedItem(session);
    if (!item) {
      console.error(JSON.stringify({ event: "unknown_purchased_item", sessionId }));
      return htmlResponse(
        renderStatusPage({
          heading: "Product Mapping Not Found",
          headingJa: "購入商品の割り当てが見つかりません",
          message: "Your payment succeeded, but the matching ZIP package could not be resolved. Please contact support.",
          messageJa: "お支払いは完了していますが商品の紐付けが見つかりませんでした。領収書を添えてご連絡ください。",
        }),
        500
      );
    }

    if (url.searchParams.get("dl") === "1") {
      if (!env.PRODUCT_ZIPS) {
        console.error(JSON.stringify({ event: "missing_kv_binding", zipKey: item.zipKey }));
        return htmlResponse(
          renderStatusPage({
            heading: "Storage Not Configured",
            headingJa: "商品ストレージが未接続です",
            message: "Download storage is not bound yet. Please contact support.",
            messageJa: "ダウンロードストレージ設定が未完了です。サポートへご連絡ください。",
          }),
          500
        );
      }

      const zipBuffer = await env.PRODUCT_ZIPS.get(item.zipKey, "arrayBuffer");
      if (!zipBuffer) {
        console.error(JSON.stringify({ event: "zip_missing_in_kv", zipKey: item.zipKey }));
        return htmlResponse(
          renderStatusPage({
            heading: "Package File Missing",
            headingJa: "商品ZIPファイルが見つかりません",
            message: "Your payment succeeded, but the package file is not uploaded yet. Please contact support.",
            messageJa: "お支払いは完了していますがファイル配置が未完了です。サポートへご連絡ください。",
          }),
          500
        );
      }

      console.info(JSON.stringify({ event: "zip_delivered", zipKey: item.zipKey, bytes: zipBuffer.byteLength }));
      return new Response(zipBuffer, {
        status: 200,
        headers: {
          "Content-Type": "application/zip",
          "Content-Disposition": `attachment; filename="${item.filename}"`,
          "Cache-Control": "no-store",
          "X-Content-Type-Options": "nosniff",
        },
      });
    }

    const downloadHref = `/download?session_id=${encodeURIComponent(sessionId)}&dl=1`;
    const setupDetails = `
      <div class="box">
        <h2>📘 30-Second OBS Studio Setup / OBSへの導入方法（30秒）</h2>
        <ol>
          <li>Unzip <code>${escapeHtml(item.filename)}</code> anywhere on your Windows or Mac PC.<br />ダウンロードしたZIPをお好きなフォルダに解凍します。</li>
          <li>In OBS Studio, click <strong>+ → Browser</strong> and check <strong>Local file</strong>.<br />OBSのソース「＋」→「ブラウザ」を追加し、「ローカルファイル」にチェックを入れます。</li>
          <li>Select the <code>.html</code> file (Width <code>1280</code> × Height <code>720</code>), then right-click → <strong>Interact</strong> to customize themes and settings!<br />解凍したHTMLを選び、右クリック→「対話」からテーマ・項目を設定できます。</li>
        </ol>
      </div>`;

    return htmlResponse(
      renderStatusPage({
        heading: "Thank You! Your Download Is Ready",
        headingJa: "ご購入ありがとうございます！ダウンロードの準備が完了しました",
        message: `Purchased item: ${item.title} (${item.filename})`,
        messageJa: "下のボタンからZIPファイルをダウンロードできます（このページをブックマークすると再ダウンロードも可能です）。",
        buttonHref: downloadHref,
        buttonLabel: `⬇ Download ${item.filename}`,
        details: setupDetails,
      }),
      200
    );
  },
};
