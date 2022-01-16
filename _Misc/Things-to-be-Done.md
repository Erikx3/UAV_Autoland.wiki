Things to be done:

## Organizational
- [ ] Wiki Documentation

- [ ] Presentation Preparation August


## Image Processing
- [ ] Integrity for image_processing package: discuss, how tvec and rvec are calculated in case of detecting multiple markers and find faulty ones --> So far take marker in the middle, else one of the other

- [ ] Integrating the camera into gazebo to test the whole setup in the simulation

## Landing Controller
- [ ] Improve mechanism of flight mode change; Currently the flight mode sometimes cannot be changed back to `stabilized` by the pilot. This is a huge safety issue.

- [ ] Set hover altitude to altitude when the flight mode has changed to `offboard`. Currently the hover altitude is fixed but changing it to the altitude when changing to offboard mode would increase the usability of the system and would make it independent of the elevation at which the Pixhawk was turned on.

- [ ] Add capability for landing (currently only hovering over target is implemented)