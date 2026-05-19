const express = require('express');
const jwt = require('jsonwebtoken');
const User = require('../models/User');
const redisClient = require('../services/redis');
const { authMiddleware } = require('../middleware/auth');
const { 
    validateRegister, 
    validateLogin, 
    handleValidationErrors 
} = require('../middleware/validation');

const router = express.Router();

// Generate JWT token
const generateToken = (userId, email, role) => {
    return jwt.sign(
        { userId, email, role },
        process.env.JWT_SECRET,
        { expiresIn: process.env.JWT_EXPIRES_IN || '7d' }
    );
};

// ==================== REGISTER ====================
router.post('/register', validateRegister, handleValidationErrors, async (req, res) => {
    try {
        const { email, password, name, role } = req.body;
        
        // Check if user already exists
        const existingUser = await User.findOne({ email });
        if (existingUser) {
            return res.status(400).json({ message: 'User already exists with this email' });
        }
        
        // Create new user
        const user = new User({
            email,
            password,
            name,
            role: role || 'student'
        });
        
        await user.save();
        
        // Generate token
        const token = generateToken(user._id, user.email, user.role);
        
        // Cache user data in Redis (1 hour)
        await redisClient.setEx(`user:${user._id}`, 3600, JSON.stringify(user.toJSON()));
        
        res.status(201).json({
            message: 'User registered successfully',
            token,
            user: user.toJSON()
        });
    } catch (error) {
        console.error('Registration error:', error);
        res.status(500).json({ message: 'Server error', error: error.message });
    }
});

// ==================== LOGIN ====================
router.post('/login', validateLogin, handleValidationErrors, async (req, res) => {
    try {
        const { email, password } = req.body;
        
        // Find user
        const user = await User.findOne({ email });
        if (!user) {
            return res.status(401).json({ message: 'Invalid credentials' });
        }
        
        // Check if account is active
        if (!user.isActive) {
            return res.status(401).json({ message: 'Account is deactivated' });
        }
        
        // Verify password
        const isValid = await user.comparePassword(password);
        if (!isValid) {
            return res.status(401).json({ message: 'Invalid credentials' });
        }
        
        // Update last login
        user.lastLogin = new Date();
        await user.save();
        
        // Generate token
        const token = generateToken(user._id, user.email, user.role);
        
        // Cache user data in Redis (1 hour)
        await redisClient.setEx(`user:${user._id}`, 3600, JSON.stringify(user.toJSON()));
        
        // Remove old token from blacklist if exists
        const oldToken = req.headers.authorization?.split(' ')[1];
        if (oldToken) {
            await redisClient.del(`blacklist:${oldToken}`);
        }
        
        res.json({
            message: 'Login successful',
            token,
            user: user.toJSON()
        });
    } catch (error) {
        console.error('Login error:', error);
        res.status(500).json({ message: 'Server error', error: error.message });
    }
});

// ==================== LOGOUT ====================
router.post('/logout', authMiddleware, async (req, res) => {
    try {
        // Add token to blacklist (until it expires)
        const decoded = jwt.decode(req.token);
        const ttl = decoded.exp - Math.floor(Date.now() / 1000);
        
        if (ttl > 0) {
            await redisClient.setEx(`blacklist:${req.token}`, ttl, 'true');
        }
        
        res.json({ message: 'Logout successful' });
    } catch (error) {
        console.error('Logout error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== VERIFY TOKEN ====================
router.get('/verify', authMiddleware, async (req, res) => {
    try {
        // Get fresh user data from cache or DB
        let user = await redisClient.get(`user:${req.userId}`);
        if (user) {
            user = JSON.parse(user);
        } else {
            user = await User.findById(req.userId).select('-password');
            if (user) {
                await redisClient.setEx(`user:${req.userId}`, 3600, JSON.stringify(user.toJSON()));
            }
        }
        
        if (!user) {
            return res.status(401).json({ valid: false, message: 'User not found' });
        }
        
        res.json({
            valid: true,
            user
        });
    } catch (error) {
        console.error('Verify error:', error);
        res.status(500).json({ valid: false, message: 'Server error' });
    }
});

// ==================== REFRESH TOKEN ====================
router.post('/refresh', authMiddleware, async (req, res) => {
    try {
        // Generate new token
        const newToken = generateToken(req.user._id, req.user.email, req.user.role);
        
        // Blacklist old token
        const decoded = jwt.decode(req.token);
        const ttl = decoded.exp - Math.floor(Date.now() / 1000);
        if (ttl > 0) {
            await redisClient.setEx(`blacklist:${req.token}`, ttl, 'true');
        }
        
        res.json({ token: newToken });
    } catch (error) {
        console.error('Refresh error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== CHANGE PASSWORD ====================
router.post('/change-password', authMiddleware, async (req, res) => {
    try {
        const { currentPassword, newPassword } = req.body;
        
        if (!currentPassword || !newPassword) {
            return res.status(400).json({ message: 'Current password and new password are required' });
        }
        
        if (newPassword.length < 6) {
            return res.status(400).json({ message: 'New password must be at least 6 characters' });
        }
        
        const user = await User.findById(req.userId);
        
        const isValid = await user.comparePassword(currentPassword);
        if (!isValid) {
            return res.status(401).json({ message: 'Current password is incorrect' });
        }
        
        user.password = newPassword;
        await user.save();
        
        // Invalidate cache
        await redisClient.del(`user:${req.userId}`);
        
        res.json({ message: 'Password changed successfully' });
    } catch (error) {
        console.error('Change password error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

module.exports = router;
