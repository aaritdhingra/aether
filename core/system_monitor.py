import psutil
try:
    import GPUtil
    GPU_AVAILABLE = True
except:
    GPU_AVAILABLE = False

class SystemMonitor:
    def __init__(self):
        self.last_net = psutil.net_io_counters()

    def get_stats(self):
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory()
        ram_pct = mem.percent
        ram_text = f"{mem.used/(1024**3):.1f}/{mem.total/(1024**3):.0f} GB"
        
        gpu = 0
        if GPU_AVAILABLE:
            try:
                gpus = GPUtil.getGPUs()
                if gpus: gpu = gpus[0].load * 100
            except: pass
        
        battery = 100
        try:
            b = psutil.sensors_battery()
            if b: battery = b.percent
        except: pass
        
        net = psutil.net_io_counters()
        net_up = (net.bytes_sent - self.last_net.bytes_sent) // 1024
        net_down = (net.bytes_recv - self.last_net.bytes_recv) // 1024
        self.last_net = net
        
        return {
            'cpu': cpu, 'ram_pct': ram_pct, 'ram_text': ram_text,
            'gpu': gpu, 'battery': battery,
            'net_up': net_up, 'net_down': net_down
        }