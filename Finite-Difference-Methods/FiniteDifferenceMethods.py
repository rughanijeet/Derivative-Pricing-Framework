# Importing libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Set max row and columns to 300 and 100
pd.set_option('display.max_rows', 300)
pd.set_option('display.max_columns', 100)

# Specify the parameters for FDM 
T    = 1                              # time to maturity in years
E    = 100                            # strike price
r    = .05                            # riskfree rate
vol  = .20                            # volatility
call = True                           # call = True

NAS  = 20                             # number of asset steps 
ds   = 2*E/NAS                        # asset step size

dt   = (0.9/vol**2/NAS**2)            # time step size, for stability - refer lecture
NTS  = int(T/dt) + 1                  # number of time steps
dt   = T/NTS                          # time step size [Expiration as int # of time steps away]

american = False                      # american = False

# Create asset steps i*ds
s = np.arange(0, (NAS+1)*ds, ds)
s

# Create time steps k*dt
# k goes from 0,1,...,10; # t goes from 1,0.9,...0
t= T-np.arange(NTS*dt,-dt,-dt)[::-1]
t

# Verify the steps size
s.shape, t.shape

# Initialize the grid with zeros
grid = np.zeros((len(s), len(t)))

# Subsume the grid points into a dataframe
# with asset price as index and time steps as columns
grid = pd.DataFrame(grid, index=s, columns=np.around(t, 3))
grid

# Set Payoff at Expiration
flag = 1 if call else -1
grid.iloc[:,-1] = np.maximum(flag * (s - E), 0)

# Verify the grid
grid

# Store payoff for early exercise
p = grid.iloc[:, -1].copy()
p

# Fill the grid
for k in range(len(t)-2, -1, -1):  # Backward in time
    for i in range(1, len(s)-1):
        delta = (grid.iloc[i+1, k+1] - grid.iloc[i-1, k+1]) / (2*ds)
        gamma = (grid.iloc[i+1, k+1] - 2*grid.iloc[i, k+1] + grid.iloc[i-1, k+1]) / (ds**2)
        theta = (-0.5 * vol**2 * s[i]**2 * gamma) - (r*s[i]*delta) + (r*grid.iloc[i, k+1])
        
        grid.iloc[i, k] = grid.iloc[i, k+1] - dt*theta
    
    # Set boundary condition at S = 0
    grid.iloc[0, k] = grid.iloc[0, k+1] * np.exp(-r*dt)
    
    # Set boundary condition at S = infinity
    grid.iloc[-1, k] = 2*grid.iloc[-2, k] - grid.iloc[-3, k]
    
    # Check for early exercise
    if american:
        discount_factor = np.exp(-r * (T - t[k]))
        grid.iloc[:, k] = np.maximum(grid.iloc[:, k], p*discount_factor)

# round grid values to 2 decimals
grid = np.around(grid,2)

# Output the option values
grid

# Print out stock, payoff and option value 
data = {
    "Stock": s,
    "Payoff": p,
    "Option": grid.iloc[:,0]
}

option_value_2D = pd.DataFrame(data)
# print(option_value_2D.to_string(index=False))
option_value_2D                         

# Plot option value and payoff
plt.plot(option_value_2D[['Payoff', 'Option']])
plt.title("Payoff vs Option Price")
plt.show()

# Create function to price options
def efdmoption(E=100, vol=0.20, r=0.05, T=1, NAS=20, call=True, american=False):

    ds   = 2* E / NAS                     # asset step size
    dt   = (0.9/vol**2/NAS**2)            # time step size, for stability
    NTS  = int(T / dt) + 1                # number of time steps
    dt   = T / NTS                        # time step size [Expiration as int # of time steps away]
    
    # Create asset steps i*ds
    s = np.arange(0, (NAS+1)*ds, ds)
    
    # Create time steps k*dt
    # k goes from 0,1,...,10; # t goes from 1,0.9,...0
    # t = np.arange(T+dt, 0, -dt)
    t= T-np.arange(NTS*dt,-dt,-dt)[::-1]
    
    # Initialize the grid with zeros
    grid = np.zeros((len(s), len(t)))
    
    # Subsume the grid points into a dataframe
    # with asset price as index and time steps as columns
    grid = pd.DataFrame(grid, index=s, columns=np.around(t, 3))
    
    # Set Payoff at Expiration
    flag = 1 if call else -1
    grid.iloc[:,-1] = np.maximum(flag * (s - E), 0)
    
    # Store payoff for early exercise
    p = grid.iloc[:, -1].copy()
    
    # Fill the grid
    for k in range(len(t)-2, -1, -1):  # Backward in time
        for i in range(1, len(s)-1):
            delta = (grid.iloc[i+1, k+1] - grid.iloc[i-1, k+1]) / (2*ds)
            gamma = (grid.iloc[i+1, k+1] - 2*grid.iloc[i, k+1] + grid.iloc[i-1, k+1]) / (ds**2)
            theta = (-0.5 * vol**2 * s[i]**2 * gamma) - (r*s[i]*delta) + (r*grid.iloc[i, k+1])
            
            grid.iloc[i, k] = grid.iloc[i, k+1] - dt*theta
        
        # Set boundary condition at S = 0
        grid.iloc[0, k] = grid.iloc[0, k+1] * np.exp(-r*dt)
        
        # Set boundary condition at S = infinity
        grid.iloc[-1, k] = 2*grid.iloc[-2, k] - grid.iloc[-3, k]
        
        # Check for early exercise
        if american:
            discount_factor = np.exp(-r * (T - t[k]))
            grid.iloc[:, k] = np.maximum(grid.iloc[:, k], p*discount_factor)
    
    # round grid values to 2 decimals
    return np.around(grid,2)

# Call the function to price options
fdm_grid = efdmoption()
fdm_grid

# option prices grid
option_grid = efdmoption(100,0.2,0.05,1,50,call=True, american=False)
# Create meshgrid for plotting
X, Y = np.meshgrid(option_grid.index, option_grid.columns)
# Create 3D plot
fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')

# Plot the surface
surf = ax.plot_surface(X, Y, option_grid.values.T, cmap='viridis', edgecolor='none')

# Title and labels
ax.set_title('Option Pricing by Explicit FDM')
ax.set_xlabel('Spot Price')
ax.set_ylabel('Time to Maturity')
ax.set_zlabel('Option Value')

# Invert Z-axis to flip the surface
ax.invert_xaxis()

# Add color bar to indicate the value scale
fig.colorbar(surf)

# Show the plot
plt.show()

