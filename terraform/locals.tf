locals {
  common_tags = {
    Project     = var.app_name
    Environment = "production"
    ManagedBy   = "terraform"
  }
}
