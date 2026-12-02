resource "aws_cloudwatch_metric_alarm" "foundry_errors" {
  for_each = local.workers

  alarm_name          = "foundry-${each.key}-errors"
  comparison_operator = "GreaterThanOrEqualToThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Lambda"
  period              = 300
  statistic           = "Sum"
  threshold           = 1
  treat_missing_data  = "notBreaching"

  dimensions = {
    FunctionName = aws_lambda_function.worker[each.key].function_name
  }
}
