from pptx import Presentation
p = Presentation(r'c:\Desktop\luminar\Machine Learning\Trian Time Delay Prediction\presentation\Train_Time_Delay_Prediction.pptx')
print(f'Slides: {len(p.slides)}')
print(f'Slide size: {p.slide_width.inches:.2f}" x {p.slide_height.inches:.2f}"')
for i, s in enumerate(p.slides, 1):
    print(f'  Slide {i:02d}: {len(s.shapes)} shapes')
