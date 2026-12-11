resource "azurerm_resource_group" "rg" {
  name     = "rg-minigames"
  location = var.location
}

resource "azurerm_kubernetes_cluster" "aks" {
  name                = "aks-minigames"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  dns_prefix          = "minigames"
  sku_tier            = "Free"                  # free control plane, pay only for the nodes

  default_node_pool {
    name            = "system"
    node_count      = var.node_count
    vm_size         = var.node_vm_size
    os_disk_size_gb = 30                        # default is 128 GB, which costs more per month
  }

  identity {
    type = "SystemAssigned"                     # Azure manages the cluster's own identity
  }

  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"             # pods get IPs from a private overlay range
    network_policy      = "calico"              # same NetworkPolicy engine as your local cluster
  }
}

output "resource_group" {
  value = azurerm_resource_group.rg.name
}

output "cluster_name" {
  value = azurerm_kubernetes_cluster.aks.name
}