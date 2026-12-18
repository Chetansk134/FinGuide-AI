
"""UI page: Debt-to-Income Calculator."""

import math

from common import CURRENCIES, dti_band, gauge_svg, html, st


def render_dti() -> None:
    html(
        '<div class="page-title">Debt-to-Income Calculator</div>'
        '<div class="page-desc">'
        'Monthly debt payments divided by gross monthly income.'
        '</div>'
    )

    symbol = st.selectbox(
        "Currency",
        list(CURRENCIES),
        format_func=lambda s: f"{s}  {CURRENCIES[s]}",
    )

    col1, col2 = st.columns(2)

    income = col1.number_input(
        f"Gross monthly income ({symbol})",
        min_value=0.0,
        value=5000.0,
        step=100.0,
    )

    debt = col2.number_input(
        f"Total monthly debt payments ({symbol})",
        min_value=0.0,
        value=1500.0,
        step=100.0,
    )

    if not st.button(
        "Calculate DTI",
        type="primary",
        use_container_width=True,
    ):
        return

    # Validate user inputs.
    if not math.isfinite(income) or not math.isfinite(debt):
        st.error("Please enter valid finite numeric values.")
        return

    if income <= 0:
        st.error("Enter a gross monthly income above zero.")
        return

    if debt < 0:
        st.error("Monthly debt payments cannot be negative.")
        return

    # Calculate DTI.
    dti = (debt / income) * 100

    _, label, colour, note = dti_band(dti)

    # Calculate the actual amount remaining after debt payments.
    remaining = income - debt

    if remaining < 0:
        remaining_text = f"-{symbol}{abs(remaining):,.0f}"
    else:
        remaining_text = f"{symbol}{remaining:,.0f}"

    html(
        f"""
        <div class="dti-card">
          <div class="gauge">
            {gauge_svg(dti, colour)}
            <div class="dti-value">{dti:.1f}%</div>
            <div class="dti-label" style="color:{colour}">
                {label}
            </div>
          </div>

          <div>
            <div class="dti-stats">
              <div class="dti-stat">
                <span>Monthly income</span>
                <b>{symbol}{income:,.0f}</b>
              </div>

              <div class="dti-stat">
                <span>Monthly debt</span>
                <b>{symbol}{debt:,.0f}</b>
              </div>

              <div class="dti-stat">
                <span>Left after debt</span>
                <b>{remaining_text}</b>
              </div>
            </div>

            <p class="dti-note">{note}</p>
          </div>
        </div>
        """
    )

    if remaining < 0:
        st.warning(
            "Your monthly debt payments exceed your gross monthly income."
        )

    st.caption(
        "Formula: (monthly debt payments ÷ gross monthly income) × 100"
    )
