import { useState,useRef } from 'react';
import Typewriter from 'typewriter-effect';
import Input from './Input';

export default function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [result, setResult] = useState(null);
  const videoFileInputRef = useRef(null);

  const handleChange = (e) => {
    setSelectedFile(e?.target?.files[0]);
  };

  
  const handleUpload = async () => {
    if (!selectedFile) {
      alert('Please select a file first!');
      return;
    }

    const formData = new FormData();
    formData.append('file', selectedFile);
    try {
      const response = await fetch("/api/predict", {
        method: 'POST',
        body: formData,
      });
      const blob = await response.blob();
      console.log("Blob type:", blob.type, "size:", blob.size);
      const videoUrl = URL.createObjectURL(blob);
      console.log("Video URL:", videoUrl);
      setResult(videoUrl)
    } catch (error) {
      console.error('Error uploading file:', error);
    }
  }

  const handleClear = () => {
    if (videoFileInputRef.current) {
      setSelectedFile(null);
      setResult(null)
      videoFileInputRef.current.value = "";
    }
  }  


  return (
    <div className="flex justify-between items-center h-screen bg-[rgb(15,15,16)]">
      <div className="text-[rgb(209,197,173)] p-8 ml-40">
        <h1 className="text-5xl font-bold">Exercise Detector</h1>
        <p className="text-xl mt-4 mb-28">Upload an image/video to detect exercises.</p>
        <div className='flex gap-8'>
          <Input fileInputRef={videoFileInputRef} selectedFile={selectedFile} handleChange={handleChange} />
        </div>
      </div>
      <div className='flex flex-col mr-40'>
        <div className='w-full h-48 bg-[rgb(146,138,121)] rounded-xl font-bold text-lg border-dashed flex justify-center items-center'>
          {result ?
            <video controls autoPlay muted className="rounded-xl w-full h-full">
              <source src={result} type="video/mp4" />
              Your browser does not support the video tag.
            </video>
          : <Typewriter
              options={{
              strings: ["Awaiting upload..."],
              autoStart: true,
              loop: true,
            }}
          />}
        </div>
        <div className="flex  justify-between mr-40 w-full">
          <button className="bg-indigo-500 hover:bg-indigo-600 text-white font-bold mt-4 px-4 py-2 rounded" onClick={handleUpload}>Upload Content </button>
          <button className="bg-indigo-500 hover:bg-indigo-600 text-white font-bold mt-4 px-6 py-2 rounded" onClick={handleClear}>Clear input</button>
        </div>
      </div>
    </div>
  );
}
