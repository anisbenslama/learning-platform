const validationResult = (req) => {
  const errors = [];
  
  if (!req.body.email) {
    errors.push({ field: 'email', message: 'Email is required' });
  } else if (!/\S+@\S+\.\S+/.test(req.body.email)) {
    errors.push({ field: 'email', message: 'Email is invalid' });
  }
  
  if (!req.body.password) {
    errors.push({ field: 'password', message: 'Password is required' });
  } else if (req.body.password.length < 6) {
    errors.push({ field: 'password', message: 'Password must be at least 6 characters' });
  }
  
  if (!req.body.name) {
    errors.push({ field: 'name', message: 'Name is required' });
  }
  
  return {
    isEmpty: () => errors.length === 0,
    array: () => errors
  };
};

module.exports = { validationResult };
