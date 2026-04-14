# Adaptive IDS - Production Deployment Guide

## 🚀 Production Deployment Options

### Option 1: Docker Compose (Recommended for Teams)

#### Prerequisites
- Docker & Docker Compose installed
- At least 2GB RAM, 2 CPU cores
- Port 80/443 available

#### Quick Deploy
```bash
# Clone and deploy
git clone <your-repo>
cd adaptive-ids
docker-compose up -d --build

# Access URLs:
# Dashboard: http://your-server:8501
# API: http://your-server:5000
```

#### Production with Nginx (Recommended)
```bash
# Install nginx
sudo apt update && sudo apt install nginx

# Copy nginx config
sudo cp nginx.conf /etc/nginx/sites-available/adaptive-ids
sudo ln -s /etc/nginx/sites-available/adaptive-ids /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# Access URLs:
# Dashboard: https://your-domain
# API: https://your-domain/api
```

### Option 2: Cloud Deployment

#### AWS EC2 + Docker
```bash
# Launch EC2 instance (t3.medium recommended)
# SSH into instance
sudo apt update
sudo apt install docker.io docker-compose
sudo systemctl start docker
sudo usermod -aG docker ubuntu

# Deploy
git clone <your-repo>
cd adaptive-ids
docker-compose up -d --build
```

#### Heroku (Simple)
```bash
# Install Heroku CLI
# Create app
heroku create your-adaptive-ids-app

# Deploy
git push heroku main
```

### Option 3: Local Server Production

#### Systemd Service (Linux)
```bash
# Copy service files
sudo cp systemd/* /etc/systemd/system/

# Enable and start services
sudo systemctl daemon-reload
sudo systemctl enable adaptive-ids-api
sudo systemctl enable adaptive-ids-dashboard
sudo systemctl start adaptive-ids-api
sudo systemctl start adaptive-ids-dashboard
```

---

## 🔧 Configuration

### Environment Variables
Create `.env` file:
```bash
FLASK_ENV=production
FLASK_DEBUG=false
SECRET_KEY=your-secret-key-here
MODEL_PATH=/app/ids_model.pkl
```

### SSL/TLS Setup
```bash
# Let's Encrypt (free SSL)
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## 📊 Monitoring & Maintenance

### Health Checks
```bash
# API health
curl https://your-domain/api/health

# Dashboard health
curl https://your-domain/health
```

### Logs
```bash
# Docker logs
docker-compose logs -f

# System logs
sudo journalctl -u adaptive-ids-api -f
sudo journalctl -u adaptive-ids-dashboard -f
```

### Updates
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose up -d --build
```

---

## 🔒 Security Considerations

### Network Security
- Use HTTPS only
- Configure firewall (UFW/iptables)
- Rate limiting with nginx
- SSL/TLS encryption

### Application Security
- Keep dependencies updated
- Regular security scans
- Model validation
- Input sanitization

### Access Control
- Team authentication (optional)
- IP whitelisting
- API rate limits
- Session management

---

## 🚨 Troubleshooting

### Common Issues

**Port conflicts:**
```bash
# Check what's using ports
sudo netstat -tulpn | grep :5000
sudo netstat -tulpn | grep :8501
```

**Memory issues:**
```bash
# Check memory usage
docker stats
free -h
```

**SSL issues:**
```bash
# Test SSL
openssl s_client -connect your-domain:443
```

---

## 📈 Scaling

### Horizontal Scaling
```bash
# Scale API instances
docker-compose up -d --scale api=3

# Load balancer configuration needed
```

### Performance Tuning
- Increase Docker memory limits
- Use production WSGI server (Gunicorn)
- Database optimization
- Caching layer

---

## 📞 Support

For deployment issues:
1. Check logs: `docker-compose logs`
2. Verify configuration
3. Test locally first
4. Check network connectivity

**Happy deploying! 🚀**