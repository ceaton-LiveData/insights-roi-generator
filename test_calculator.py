from schemas import ROIInput
from calculator import calculate_roi

test_input = ROIInput(
    or_count=10,
    or_cost_per_minute=50,
    revenue_per_case=2500,
    block_utilization_pct=55,
    prime_time_utilization_pct=65,
    fcots_pct=70,
    median_turnover_minutes=35,
    cancellation_rate_pct=8,
    scheduling_accuracy_pct=78
)

result = calculate_roi(test_input)

print("=" * 60)
print("INSIGHTS ROI CALCULATOR - TEST RESULTS")
print("=" * 60)
print()
print("FACILITY INPUTS:")
print(f"  Operating Rooms:        {test_input.or_count}")
print(f"  Block Utilization:      {test_input.block_utilization_pct}%")
print(f"  Cancellation Rate:      {test_input.cancellation_rate_pct}%")
print(f"  FCOTS:                  {test_input.fcots_pct}%")
print(f"  Turnover Time:          {test_input.median_turnover_minutes} min")
print(f"  Revenue per Case:       ${test_input.revenue_per_case:,}")
print(f"  OR Cost per Minute:     ${test_input.or_cost_per_minute}")
print()
print("=" * 60)

for scenario in ["conservative", "realistic", "optimistic"]:
    s = result.scenarios[scenario]
    print()
    print(f"  {scenario.upper()} SCENARIO")
    print(f"  {s.scenario_description}")
    print(f"  Timeline: {s.timeline_months} months")
    print()
    print(f"  Metrics Improvement:")
    print(f"    Block Utilization:  {s.metrics_before.block_utilization_pct}% -> {s.metrics_after.block_utilization_pct}%")
    print(f"    Cancellation Rate:  {s.metrics_before.cancellation_rate_pct}% -> {s.metrics_after.cancellation_rate_pct}%")
    print(f"    FCOTS:              {s.metrics_before.fcots_pct}% -> {s.metrics_after.fcots_pct}%")
    print(f"    Turnover:           {s.metrics_before.median_turnover_minutes} -> {s.metrics_after.median_turnover_minutes} min")
    print()
    print(f"  Value Creation:")
    print(f"    Unlocked Capacity:  ${s.breakdown.unlocked_capacity_revenue:>10,.0f}  ({s.detail.cases_added} cases)")
    print(f"    Cancel Protection:  ${s.breakdown.cancellation_protection:>10,.0f}  ({s.detail.cancellations_avoided} avoided)")
    print(f"    Overtime Savings:   ${s.breakdown.overtime_savings:>10,.0f}")
    print(f"    ----------------------------------------")
    print(f"    Total Benefit:      ${s.annual_benefit:>10,.0f}")
    print()
    print(f"  ROI Summary:")
    print(f"    Annual Cost:        ${s.annual_cost:>10,}")
    print(f"    Net Benefit:        ${s.net_benefit:>10,.0f}")
    print(f"    ROI:                {s.roi_percent:>10.0f}%")
    print(f"    Payback:            {s.payback_months:>10.1f} months")
    print()
    print("-" * 60)

print()
print("Test complete.")
