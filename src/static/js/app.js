document.addEventListener("DOMContentLoaded", () => {
    // State
    let currentTab = "dashboard";
    let cloudData = null;

    // DOM Elements
    const navDashboard = document.getElementById("nav-dashboard");
    const navInstances = document.getElementById("nav-instances");
    const navS3 = document.getElementById("nav-s3");
    const navRds = document.getElementById("nav-rds");
    const refreshBtn = document.getElementById("refresh-btn");
    const refreshIcon = refreshBtn.querySelector("i");
    
    const metricInstances = document.getElementById("metric-running-instances");
    const metricCpu = document.getElementById("metric-cpu-load");
    const cpuProgress = document.getElementById("cpu-progress");
    const metricNetwork = document.getElementById("metric-network");
    
    const sectionTitle = document.getElementById("section-title");
    const sectionSubtitle = document.getElementById("section-subtitle");
    
    const groupEc2 = document.getElementById("group-ec2");
    const groupS3 = document.getElementById("group-s3");
    const groupRds = document.getElementById("group-rds");
    const secondaryGrid = document.getElementById("dashboard-secondary-grid");
    
    const ec2List = document.getElementById("ec2-list");
    const s3List = document.getElementById("s3-list");
    const rdsList = document.getElementById("rds-list");
    const toastContainer = document.getElementById("toast-container");

    // Toast helper
    function showToast(message, type = "success") {
        const toast = document.createElement("div");
        toast.className = `toast ${type}`;
        
        let icon = "fa-circle-check";
        if (type === "error") icon = "fa-circle-exclamation";
        else if (type === "info") icon = "fa-circle-info";
        
        toast.innerHTML = `
            <i class="fa-solid ${icon}"></i>
            <span>${message}</span>
        `;
        toastContainer.appendChild(toast);
        
        // Remove toast after 3s
        setTimeout(() => {
            toast.style.opacity = "0";
            toast.style.transform = "translateX(50px)";
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }

    // Refresh cloud resources
    async function fetchResources(silent = false) {
        if (!silent) refreshIcon.classList.add("spinning");
        try {
            const response = await fetch("/api/resources");
            if (!response.ok) throw new Error("Failed to fetch cloud resources");
            
            const data = await response.json();
            if (data) {
                cloudData = data;
                updateUI();
                if (!silent) showToast("Cloud resources synchronized successfully.", "success");
            }
        } catch (error) {
            console.error(error);
            showToast("Sync error: Could not connect to AWS mock server.", "error");
        } finally {
            if (!silent) refreshIcon.classList.remove("spinning");
        }
    }

    // Toggle EC2 state
    async function toggleInstance(instanceId, btn) {
        const originalHtml = btn.innerHTML;
        btn.disabled = true;
        btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Pending...`;
        
        try {
            const response = await fetch(`/api/resource/${instanceId}/toggle`, {
                method: "POST"
            });
            if (!response.ok) throw new Error("Toggle operation failed");
            
            const data = await response.json();
            if (data.success) {
                // Update local state and trigger UI update silently
                const inst = cloudData.resources.instances.find(i => i.id === instanceId);
                if (inst) {
                    Object.assign(inst, data.instance);
                }
                
                // Fetch metrics again to sync numbers
                await fetchResources(true);
                
                showToast(`${data.instance.name} is now ${data.instance.status}.`, "success");
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error(error);
            showToast(`Error updating instance: ${error.message}`, "error");
            btn.disabled = false;
            btn.innerHTML = originalHtml;
        }
    }

    // Render logic
    function updateUI() {
        if (!cloudData) return;

        // 1. Update overall Metrics
        const metrics = cloudData.metrics;
        metricInstances.textContent = `${metrics.running_count} / ${metrics.total_count}`;
        metricCpu.textContent = metrics.cpu_utilization;
        cpuProgress.style.width = metrics.cpu_utilization;
        metricNetwork.textContent = metrics.network_in;

        // 2. Adjust visibility based on active tab
        if (currentTab === "dashboard") {
            sectionTitle.textContent = "All Cloud Resources";
            sectionSubtitle.textContent = "Manage state, review status, and simulate cloud actions.";
            groupEc2.style.display = "block";
            groupS3.style.display = "block";
            groupRds.style.display = "block";
            secondaryGrid.style.display = "grid";
        } else if (currentTab === "instances") {
            sectionTitle.textContent = "EC2 Instances";
            sectionSubtitle.textContent = "Launch, stop, and configure virtual servers in the cloud.";
            groupEc2.style.display = "block";
            groupS3.style.display = "none";
            groupRds.style.display = "none";
            secondaryGrid.style.display = "none";
        } else if (currentTab === "s3") {
            sectionTitle.textContent = "Simple Storage Service (S3)";
            sectionSubtitle.textContent = "Review object storage buckets, sizes, and file metrics.";
            groupEc2.style.display = "none";
            groupS3.style.display = "block";
            groupRds.style.display = "none";
            secondaryGrid.style.display = "block";
        } else if (currentTab === "rds") {
            sectionTitle.textContent = "Relational Database Service (RDS)";
            sectionSubtitle.textContent = "Monitor running Postgres/MySQL DB instances and network endpoints.";
            groupEc2.style.display = "none";
            groupS3.style.display = "none";
            groupRds.style.display = "block";
            secondaryGrid.style.display = "block";
        }

        // 3. Render EC2 Table
        const instances = cloudData.resources.instances;
        ec2List.innerHTML = instances.map(inst => {
            const isRunning = inst.status === "running";
            const actionText = isRunning ? "Stop" : "Start";
            const actionClass = isRunning ? "stop" : "start";
            const actionIcon = isRunning ? "fa-power-off" : "fa-play";
            
            return `
                <tr>
                    <td>
                        <div class="resource-name">${inst.name}</div>
                        <div class="resource-id">${inst.id}</div>
                    </td>
                    <td><span class="type-badge">${inst.type}</span></td>
                    <td>
                        <span class="status-pill ${inst.status}">
                            <span class="status-pill-dot"></span>
                            ${inst.status}
                        </span>
                    </td>
                    <td><span style="font-family: monospace;">${inst.ip}</span></td>
                    <td>${inst.uptime}</td>
                    <td>
                        <button class="btn-control ${actionClass}" data-id="${inst.id}">
                            <i class="fa-solid ${actionIcon}"></i> ${actionText}
                        </button>
                    </td>
                </tr>
            `;
        }).join("");

        // Attach event listeners to newly created control buttons
        document.querySelectorAll(".btn-control").forEach(btn => {
            btn.addEventListener("click", (e) => {
                const instanceId = btn.getAttribute("data-id");
                toggleInstance(instanceId, btn);
            });
        });

        // 4. Render S3 List
        const buckets = cloudData.resources.s3_buckets;
        s3List.innerHTML = buckets.map(bucket => `
            <div class="grid-card">
                <div class="card-main">
                    <i class="fa-solid fa-folder-open card-icon"></i>
                    <div>
                        <div class="card-title">${bucket.name}</div>
                        <div class="card-subtitle">Region: ${bucket.region}</div>
                    </div>
                </div>
                <div class="card-stats">
                    <div class="card-stat-val">${bucket.size}</div>
                    <div class="card-stat-desc">${bucket.files.toLocaleString()} objects</div>
                </div>
            </div>
        `).join("");

        // 5. Render RDS List
        const rds = cloudData.resources.rds_instances;
        rdsList.innerHTML = rds.map(db => `
            <div class="grid-card">
                <div class="card-main">
                    <i class="fa-solid fa-database card-icon"></i>
                    <div>
                        <div class="card-title">${db.id}</div>
                        <div class="card-subtitle">${db.engine} • ${db.class}</div>
                    </div>
                </div>
                <div class="card-stats">
                    <span class="status-pill available">
                        <span class="status-pill-dot"></span>
                        ${db.status}
                    </span>
                    <div class="card-stat-desc" style="font-size:0.65rem; font-family: monospace; max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${db.endpoint}">
                        ${db.endpoint}
                    </div>
                </div>
            </div>
        `).join("");
    }

    // Navigation logic
    function setTab(tabName, activeNavElement) {
        currentTab = tabName;
        
        // Update menu visual states
        document.querySelectorAll(".nav-item").forEach(item => {
            item.classList.remove("active");
        });
        activeNavElement.classList.add("active");
        
        updateUI();
    }

    // Nav Bindings
    navDashboard.addEventListener("click", (e) => { e.preventDefault(); setTab("dashboard", navDashboard); });
    navInstances.addEventListener("click", (e) => { e.preventDefault(); setTab("instances", navInstances); });
    navS3.addEventListener("click", (e) => { e.preventDefault(); setTab("s3", navS3); });
    navRds.addEventListener("click", (e) => { e.preventDefault(); setTab("rds", navRds); });

    refreshBtn.addEventListener("click", () => fetchResources(false));

    // Initial Fetch
    fetchResources(false);
});
