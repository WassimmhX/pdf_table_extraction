import shutil

from paddleocr import PaddleOCR
import os
from pdf2image import convert_from_path
import tensorflow as tf
import numpy as np
import pandas as pd
import cv2
import fitz
from PIL import Image
import inference

def ocr(img):
    result=ocr1.ocr(img)
    return result
def unsharp_mask(image, kernel_size=(5, 5), sigma=2.0, amount=2.0, threshold=0):
  """Return a sharpened version of the image, using an unsharp mask."""
  blurred = cv2.GaussianBlur(image, kernel_size, sigma)
  sharpened = float(amount + 1) * image - float(amount) * blurred
  sharpened = np.maximum(sharpened, np.zeros(sharpened.shape))
  sharpened = np.minimum(sharpened, 255 * np.ones(sharpened.shape))
  sharpened = sharpened.round().astype(np.uint8)
  if threshold > 0:
    low_contrast_mask = np.absolute(image - blurred) < threshold
    np.copyto(sharpened, image, where=low_contrast_mask)
  return sharpened
def cleanImg(img):
  width, height = img.size
  new_size = width*6, height*6
  img = img.resize(new_size, Image.LANCZOS)
  img = img.convert('L')
  img = img.point(lambda x: 0 if x < 155 else 255, '1')
  img=img.convert('RGB')
  open_cv_image = np.array(img)
  # Convert RGB to BGR
  open_cv_image = open_cv_image[:, :, ::-1].copy()
  return open_cv_image
def getImageTable(table,i,path):
  x_1=int(table[0])
  y_1=int(table[1])
  x_2=int(table[2])
  y_2=int(table[3])
  im=cv2.imread(path)
  return im[y_1:y_2,x_1:x_2]

def getTexts_Boxes_Probabilities(output):
  boxes=[line[0] for line in output[0]]
  texts=[line[1][0] for line in output[0]]
  probabilities= [line[1][1] for line in output[0]]
  return texts,boxes,probabilities

def setBoxes(image,boxes):
  im=image.copy()
  horiz_boxes=[]
  vert_boxes=[]
  for box in boxes:
    x_h,x_v=0,int(box[0][0])
    y_h,y_v=int(box[0][1]),0
    w_h,w_v=image_width,int(box[2][0]-box[0][0])
    h_h,h_v=int(box[2][1]-box[0][1]),image_height
    horiz_boxes.append((x_h,y_h,x_h+w_h,y_h+h_h))
    vert_boxes.append((x_v,y_v,x_v+w_v,y_h+h_h))
    cv2.rectangle(im,(x_h,y_h),(x_h+w_h,y_h+h_h),(255,0,0),1)
    cv2.rectangle(im,(x_v,y_v),(x_v+w_v,y_v+h_v),(0,255,0),1)
  return horiz_boxes,vert_boxes

def intersection(box_1, box_2):
  return [box_2[0], box_1[1],box_2[2], box_1[3]]

def iou(box_1, box_2):

  x_1 = max(box_1[0], box_2[0])
  y_1 = max(box_1[1], box_2[1])
  x_2 = min(box_1[2], box_2[2])
  y_2 = min(box_1[3], box_2[3])

  inter = abs(max((x_2 - x_1, 0)) * max((y_2 - y_1), 0))
  if inter == 0:
      return 0

  box_1_area = abs((box_1[2] - box_1[0]) * (box_1[3] - box_1[1]))
  box_2_area = abs((box_2[2] - box_2[0]) * (box_2[3] - box_2[1]))

  return inter / float(box_1_area + box_2_area - inter)

model = inference.get_model("tablefrompdf/4",api_key="TlS7zjm2GGKVhJngeDFg")
ocr1=PaddleOCR(lang="en",use_gpu=False)
pdfs="wwwroot/pythonProject/pdfs"
imgs="wwwroot/pythonProject/images"
for file in os.listdir(pdfs):
  if file.upper().endswith(".PDF"):
    pp=True
    if os.path.basename(file)[:-4].isnumeric():
      doc=fitz.open(pdfs+"/"+file)
      for page in doc:
          tables=page.find_tables()
          tb=0
          for table in tables:
            pp=False
            df=pd.DataFrame(table.extract())
            df.to_excel(f"wwwroot/pythonProject/result1/{os.path.basename(file)[:-4]}_{tb}.xlsx")
            tb+=1
    if pp:
      images = convert_from_path(pdfs+"/"+file,dpi=300,poppler_path=r"wwwroot\pythonProject\Release-24.07.0-0\poppler-24.07.0\Library\bin")
      #os.mkdir(imgs)
      for i in range(len(images)):
        images[i].save(f"wwwroot/pythonProject/images/{file[:-4]}_{i}.jpg","JPEG")
      for image in range(len(images)):
        path=f"wwwroot/pythonProject/images/{file[:-4]}_{image}.jpg"
        image_cv=cv2.imread(path)
        #image_cv=unsharp_mask(image_cv)
        results=model.infer(image_cv)[0]
        tables=[]
        for i in results.predictions:
          if i.class_name=="table":
            table=[]
            table.append(i.x-(i.width/2))
            table.append(i.y-(i.height/2))
            table.append(i.x+(i.width/2))
            table.append(i.y+(i.height/2))
            tables.append(table)
        for it in range(len(tables)):
          table_img=getImageTable(tables[it],it,path)
          output=ocr(table_img)
          if output[0] is None:
            continue
          texts,boxes,probabilities=getTexts_Boxes_Probabilities(output)
          if "Order No." in texts:
            tables[it][1]=tables[it][1]+150
            table_img=getImageTable(tables[it],it,path)
            output=ocr(table_img)
            texts,boxes,probabilities=getTexts_Boxes_Probabilities(output)
          elif "UPC/EAN" in texts:
            tables[it][0]=0
            table_img=getImageTable(tables[it],it,path)
            output=ocr(table_img)
            texts,boxes,probabilities=getTexts_Boxes_Probabilities(output)
          image_height=table_img.shape[0]
          image_width=table_img.shape[1]
          horiz_boxes,vert_boxes=setBoxes(table_img,boxes)
          horiz_out = tf.image.non_max_suppression(
              horiz_boxes,
              probabilities,
              max_output_size = 1000,
              iou_threshold=0.1,
              score_threshold=float('-inf'),
              name=None
          )
          horiz_lines=np.sort(np.array(horiz_out))
          vert_out = tf.image.non_max_suppression(
              vert_boxes,
              probabilities,
              max_output_size = 1000,
              iou_threshold=0.1,
              score_threshold=float('-inf'),
              name=None
          )
          vert_lines=np.sort(np.array(vert_out))
          out_array = [["" for i in range(len(vert_lines))] for j in range(len(horiz_lines))]
          unordered_boxes = []
          for i in vert_lines:
            unordered_boxes.append(vert_boxes[i][0])
          ordered_boxes = np.argsort(unordered_boxes)
          for i in range(len(horiz_lines)):
            for j in range(len(vert_lines)):
              resultant = intersection(horiz_boxes[horiz_lines[i]], vert_boxes[vert_lines[ordered_boxes[j]]] )

              for b in range(len(boxes)):
                the_box = [boxes[b][0][0],boxes[b][0][1],boxes[b][2][0],boxes[b][2][1]]
                if(iou(resultant,the_box)>0.1):
                  out_array[i][j] = texts[b]
          out_array=np.array(out_array)
          l=[]
          for i in range(len(out_array[0])):
            t=[j[i] for j in out_array]
            l.append(t)
          l1=l
          for i in range(0,len(l)-2):
            for j in range(i+1,len(l)-1):
              if j<len(l) and l[i]==l[j]:
                l1.remove(l[i])
          l=l1
          k=[]
          for i in range(len(l[0])):
            t=[j[i] for j in l]
            k.append(t)
          tt=[]
          for line in k:
            for word in line:
              if word.isnumeric():
                tt.append(line)
                break
          if tt==[]:
            continue
          MSRP=False
          for c in range(len(k)):
            for p in range(len(k[c])):
              if k[c][p]=="MSRP":

                if k[c][p+1]=="":
                  MSRP=True
                  MSRP_c=c
                  MSRP_p=p
                break
          if MSRP:
            for h in range(MSRP_c+1,len(k)):
              if k[h][MSRP_p]=="":
                k[h][MSRP_p]=k[h][MSRP_p+1]
                k[h][MSRP_p+1]=""
          pd.DataFrame(k).to_excel(f"wwwroot/pythonProject/result1/{os.path.basename(path)[:-4]}_{it}.xlsx")
      shutil.rmtree("wwwroot\pythonProject\images")
      os.mkdir("wwwroot\pythonProject\images")
tables=[]
for i in results.predictions:
  if i.class_name=="table":
    table=[]
    table.append(i.x-(i.width/2))
    table.append(i.y-(i.height/2))
    table.append(i.x+(i.width/2))
    table.append(i.y+(i.height/2))
    tables.append(table)
for it in range(len(tables)):
  table_img=getImageTable(tables[it],it,path)
  #filter = np.array([[0,0,-1,0,0],[0,-1,-2,-1,0],[-1,-2,16,-2,-1],[0,-1,-2,-1,0],[0,0,-1,0,0]])
  #mexican_hat_img1=cv2.filter2D(table_img,-1,filter)
  #cv2.imwrite(f"_{it}.jpg",table_img)
  #table_img =mexican_hat_img1
  output=ocr(table_img)
  if output[0] is None:
    continue
  texts,boxes,probabilities=getTexts_Boxes_Probabilities(output)
  if "Order No." in texts:
    tables[it][1]=tables[it][1]+150
    table_img=getImageTable(tables[it],it,path)
    output=ocr(table_img)
    texts,boxes,probabilities=getTexts_Boxes_Probabilities(output)
  elif "UPC/EAN" in texts:
    tables[it][0]=0
    table_img=getImageTable(tables[it],it,path)
    output=ocr(table_img)
    texts,boxes,probabilities=getTexts_Boxes_Probabilities(output)
  image_height=table_img.shape[0]
  image_width=table_img.shape[1]
  horiz_boxes,vert_boxes=setBoxes(table_img,boxes)
  horiz_out = tf.image.non_max_suppression(
      horiz_boxes,
      probabilities,
      max_output_size = 1000,
      iou_threshold=0.1,
      score_threshold=float('-inf'),
      name=None
  )
  horiz_lines=np.sort(np.array(horiz_out))
  vert_out = tf.image.non_max_suppression(
      vert_boxes,
      probabilities,
      max_output_size = 1000,
      iou_threshold=0.1,
      score_threshold=float('-inf'),
      name=None
  )
  vert_lines=np.sort(np.array(vert_out))
  out_array = [["" for i in range(len(vert_lines))] for j in range(len(horiz_lines))]
  unordered_boxes = []
  for i in vert_lines:
    unordered_boxes.append(vert_boxes[i][0])
  ordered_boxes = np.argsort(unordered_boxes)
  for i in range(len(horiz_lines)):
    for j in range(len(vert_lines)):
      resultant = intersection(horiz_boxes[horiz_lines[i]], vert_boxes[vert_lines[ordered_boxes[j]]] )

      for b in range(len(boxes)):
        the_box = [boxes[b][0][0],boxes[b][0][1],boxes[b][2][0],boxes[b][2][1]]
        if(iou(resultant,the_box)>0.1):
          out_array[i][j] = texts[b]
  out_array=np.array(out_array)
  l=[]
  for i in range(len(out_array[0])):
    t=[j[i] for j in out_array]
    l.append(t)
  l1=l
  for i in range(0,len(l)-2):
    for j in range(i+1,len(l)-1):
      if j<len(l) and l[i]==l[j]:
        l1.remove(l[i])
  l=l1
  k=[]
  for i in range(len(l[0])):
    t=[j[i] for j in l]
    k.append(t)
  tt=[]
  for line in k:
    for word in line:
      if word.isnumeric():
        tt.append(line)
        break
  if tt==[]:
    continue
  MSRP=False
  for c in range(len(k)):
    for p in range(len(k[c])):
      if k[c][p]=="MSRP":

        if k[c][p+1]=="":
          MSRP=True
          MSRP_c=c
          MSRP_p=p
        break
  if MSRP:
    for h in range(MSRP_c+1,len(k)):
      if k[h][MSRP_p]=="":
        k[h][MSRP_p]=k[h][MSRP_p+1]
        k[h][MSRP_p+1]=""
  pd.DataFrame(k).to_excel(f"wwwroot/pythonProject/_{it}.xlsx")