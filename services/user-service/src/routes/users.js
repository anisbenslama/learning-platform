const express = require('express');
const User = require('../models/User');
const redisClient = require('../services/redis');
const { authMiddleware, authorize } = require('../middleware/auth');
const { validateUpdate, handleValidationErrors } = require('../middleware/validation');

const router = express.Router();

// ==================== GET ALL USERS (Admin only) ====================
router.get('/', authMiddleware, authorize('admin'), async (req, res) => {
    try {
        const { page = 1, limit = 10, role } = req.query;
        const query = {};
        
        if (role) query.role = role;
        
        const users = await User.find(query)
            .select('-password')
            .limit(limit * 1)
            .skip((page - 1) * limit)
            .sort({ createdAt: -1 });
        
        const total = await User.countDocuments(query);
        
        res.json({
            users,
            totalPages: Math.ceil(total / limit),
            currentPage: page,
            total
        });
    } catch (error) {
        console.error('Get users error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== GET CURRENT USER ====================
router.get('/me', authMiddleware, async (req, res) => {
    try {
        // Try to get from cache
        let user = await redisClient.get(`user:${req.userId}`);
        if (user) {
            user = JSON.parse(user);
            return res.json(user);
        }
        
        // Get from database
        const userData = await User.findById(req.userId).select('-password');
        if (!userData) {
            return res.status(404).json({ message: 'User not found' });
        }
        
        // Cache for next time
        await redisClient.setEx(`user:${req.userId}`, 3600, JSON.stringify(userData.toJSON()));
        
        res.json(userData);
    } catch (error) {
        console.error('Get current user error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== GET USER BY ID ====================
router.get('/:userId', async (req, res) => {
    try {
        const { userId } = req.params;
        
        // Try from cache
        let user = await redisClient.get(`user:${userId}`);
        if (user) {
            user = JSON.parse(user);
            return res.json(user);
        }
        
        // Get from database
        const userData = await User.findById(userId).select('-password');
        if (!userData) {
            return res.status(404).json({ message: 'User not found' });
        }
        
        // Cache for 1 hour
        await redisClient.setEx(`user:${userId}`, 3600, JSON.stringify(userData.toJSON()));
        
        res.json(userData);
    } catch (error) {
        console.error('Get user error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== UPDATE CURRENT USER ====================
router.put('/me', authMiddleware, validateUpdate, handleValidationErrors, async (req, res) => {
    try {
        const { name, bio, email } = req.body;
        const updateData = {};
        
        if (name) updateData.name = name;
        if (bio) updateData.bio = bio;
        if (email) updateData.email = email;
        
        const user = await User.findByIdAndUpdate(
            req.userId,
            { ...updateData, updatedAt: Date.now() },
            { new: true, runValidators: true }
        ).select('-password');
        
        if (!user) {
            return res.status(404).json({ message: 'User not found' });
        }
        
        // Invalidate cache
        await redisClient.del(`user:${req.userId}`);
        
        res.json(user);
    } catch (error) {
        console.error('Update user error:', error);
        if (error.code === 11000) {
            return res.status(400).json({ message: 'Email already exists' });
        }
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== DELETE CURRENT USER ====================
router.delete('/me', authMiddleware, async (req, res) => {
    try {
        const user = await User.findByIdAndDelete(req.userId);
        if (!user) {
            return res.status(404).json({ message: 'User not found' });
        }
        
        // Invalidate cache
        await redisClient.del(`user:${req.userId}`);
        
        // Blacklist current token
        await redisClient.setEx(`blacklist:${req.token}`, 86400, 'true');
        
        res.json({ message: 'User deleted successfully' });
    } catch (error) {
        console.error('Delete user error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== GET USER COURSES ====================
router.get('/me/courses', authMiddleware, async (req, res) => {
    try {
        const user = await User.findById(req.userId).select('enrolledCourses createdCourses');
        
        res.json({
            enrolled: user.enrolledCourses || [],
            created: user.createdCourses || []
        });
    } catch (error) {
        console.error('Get user courses error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== ENROLL IN COURSE ====================
router.post('/me/enroll/:courseId', authMiddleware, async (req, res) => {
    try {
        const { courseId } = req.params;
        
        const user = await User.findById(req.userId);
        
        // Check if already enrolled
        const alreadyEnrolled = user.enrolledCourses.some(c => c.courseId === courseId);
        if (alreadyEnrolled) {
            return res.status(400).json({ message: 'Already enrolled in this course' });
        }
        
        user.enrolledCourses.push({ courseId, enrolledAt: new Date(), progress: 0 });
        await user.save();
        
        // Invalidate cache
        await redisClient.del(`user:${req.userId}`);
        
        res.json({ message: 'Successfully enrolled in course' });
    } catch (error) {
        console.error('Enroll error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

// ==================== UPDATE COURSE PROGRESS ====================
router.put('/me/progress/:courseId', authMiddleware, async (req, res) => {
    try {
        const { courseId } = req.params;
        const { progress } = req.body;
        
        if (progress < 0 || progress > 100) {
            return res.status(400).json({ message: 'Progress must be between 0 and 100' });
        }
        
        const user = await User.findById(req.userId);
        
        const enrollment = user.enrolledCourses.find(c => c.courseId === courseId);
        if (!enrollment) {
            return res.status(404).json({ message: 'Not enrolled in this course' });
        }
        
        enrollment.progress = progress;
        await user.save();
        
        // Invalidate cache
        await redisClient.del(`user:${req.userId}`);
        
        res.json({ message: 'Progress updated', progress });
    } catch (error) {
        console.error('Update progress error:', error);
        res.status(500).json({ message: 'Server error' });
    }
});

module.exports = router;
